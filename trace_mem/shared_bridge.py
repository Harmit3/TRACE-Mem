"""Loopback-only shared fictional practice service. The browser owner reviews every source."""
from contextlib import closing
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import json
import os
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
from urllib.request import Request, ProxyHandler, build_opener, HTTPRedirectHandler
from urllib.error import URLError

from trace_mem.mcp_store import Practice, initialize, LABEL
from trace_mem.practice_v6 import ACTOR, action
from trace_mem import site_assist

PORT=38761
ORIGIN="chrome-extension://phoghnbkiocpmfoobdkekhjbogbelonb"
CLIENTS=("codex","claude")


def local_answer(store,p):
    from trace_mem.memory import Fact,Source
    from trace_mem.reader_v5 import answer
    from trace_mem.providers import ProviderConfig
    from trace_mem.universal_v5 import NativeProvider
    model=p["model"]
    question=p["question"]
    if model not in ("qwen2.5:7b-instruct-q4_K_M","llama3.2:3b","deepseek-r1:1.5b") or not isinstance(question,str) or not 0<len(question.strip())<=500:
        raise ValueError("Choose a supported installed model and a bounded question")
    day=date.fromisoformat(p["date"])
    def current():
        return store.read(ACTOR,"recall",p["label"],str(day),1)["evidence"]
    rows=current()
    facts=[Fact(r["id"],"practice",r["label"],r["value"],Source(date.fromisoformat(r["observed"]),r["source"]),
                date.fromisoformat(r["start"]),date.fromisoformat(r["end"]) if r["end"] else None)
           for r in rows if date.fromisoformat(r["observed"])<=day]
    with TemporaryDirectory() as tmp:
        provider=NativeProvider(ProviderConfig("ollama",model,1,seed=23,context_tokens=4096,max_output_tokens=192),Path(tmp)/"usage.sqlite")
        result=answer(provider,question,facts,day,"short")
        if current()!=rows:
            raise ValueError("Evidence changed during generation")
        return dict(answer=result.text,citations=result.citations,usage=provider.stats())


class SharedPractice(Practice):
    occurrence_grants=True

    def share(self, agent, label, ids):
        if agent not in CLIENTS or not isinstance(label,str) or not re.fullmatch(LABEL,label):
            raise ValueError("Choose a client and a valid label")
        if not isinstance(ids,list) or len(ids)>12 or any(not isinstance(i,str) for i in ids):
            raise ValueError("Select up to twelve saved versions")
        with self.transaction() as db:
            rows=db.execute("SELECT id FROM facts WHERE label=?",(label,)).fetchall()
            if set(ids)-{r[0] for r in rows}:
                raise ValueError("The selection has changed. Recall the label again.")
            db.execute("DELETE FROM shares WHERE agent=? AND id IN (SELECT id FROM facts WHERE label=?)",(agent,label))
            db.executemany("INSERT INTO shares VALUES(?,?)",[(agent,i) for i in set(ids)])
            db.execute("INSERT OR REPLACE INTO grants VALUES(?,?,?,?,?)",(agent,label,bool(ids),bool(ids),bool(ids)))
            db.execute("UPDATE proposals SET state='stale',value=NULL,source=NULL WHERE agent=? AND label=? AND state='pending'",(agent,label))
        return {"status":"Shared selected versions" if ids else "Access revoked"}


def open_shared(root, *, release=False):
    root=Path(root)
    if (root/"rc-fictional-profile").exists() and not release:
        raise ValueError("Open the protected RC profile from its release launcher.")
    marker=root/"extension-practice-v1"
    if not root.exists():
        initialize(root)
        store=SharedPractice(root)
        with store.transaction() as db:
            db.execute("CREATE TABLE shares(agent TEXT,id TEXT,PRIMARY KEY(agent,id))")
            db.execute("CREATE TRIGGER purge_shares AFTER DELETE ON facts BEGIN DELETE FROM shares WHERE id=OLD.id; END")
        for client in CLIENTS:
            (root/(client+".json")).write_text(json.dumps({"client":client,"token":secrets.token_urlsafe(32)}))
        marker.touch()
    if not marker.is_file():
        raise ValueError("Choose a new dedicated extension practice folder")
    if (root/"practice.dpapi").is_file():
        from trace_mem.sealed_practice import ProtectedPractice
        store=ProtectedPractice(root)
    else:
        store=SharedPractice(root)
    site_assist.setup(store)
    return store


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def remote_dispatch(path):
    cfg=json.loads(Path(path).read_bytes())
    opener=build_opener(ProxyHandler({}),NoRedirect())
    def dispatch(name,args):
        req=Request(f"http://127.0.0.1:{PORT}/mcp",json.dumps({"name":name,"arguments":args}).encode(),
                    {"Content-Type":"application/json","Authorization":"Bearer "+cfg["token"]})
        try:
            with opener.open(req,timeout=10) as resp:
                return json.load(resp)
        except URLError:
            raise ValueError("Shared bridge unavailable or request denied") from None
    return dispatch


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self,code,data):
        body=json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        s=self.server
        if self.headers.get("Host")!=f"127.0.0.1:{s.server_port}":
            return self.reply(403,{"error":"Invalid host"})
        auth=self.headers.get("Authorization","")
        if not auth.isascii():
            return self.reply(403,{"error":"Invalid authorization"})
        origin=self.headers.get("Origin")
        owner=self.path=="/owner" and origin==ORIGIN and secrets.compare_digest(auth,"Bearer "+s.owner_key)
        agent=next((k for k,v in s.keys.items() if secrets.compare_digest(auth,"Bearer "+v)),None)
        if not owner and not (self.path=="/mcp" and origin is None and agent):
            return self.reply(403,{"error":"Pair with the current bridge or check the client binding"})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if self.headers.get("Content-Type")!="application/json" or not 0<size<=8192:
                raise ValueError("Expected bounded JSON")
            p=json.loads(self.rfile.read(size))
            if not isinstance(p,dict):
                raise ValueError("Expected an object")
            if owner:
                op=p.get("op")
                if op=="status":
                    result={"status":"Connected","local_reader":"reviewed lookup" if getattr(s,"release_desk",False) else "V5"}
                elif op=="share":
                    result=s.store.share(p["client"],p["label"],p["ids"])
                elif op=="siteGrantBatch":
                    result=site_assist.grant_versions(s.store,p["site"],p["project"],p["selections"])
                elif op=="siteGrant":
                    result=site_assist.grant(s.store,p)
                elif op in ("candidates","compose"):
                    result=site_assist.assist(s.store,p)
                elif op=="recall":
                    day=date.fromisoformat(p["date"]).isoformat()
                    result=s.store.read(ACTOR,"recall",p["label"],day,1)
                elif op=="ask" and getattr(s,"release_desk",False):
                    day=date.fromisoformat(p["date"]).isoformat()
                    rows=s.store.read(ACTOR,"recall",p["label"],day,1)["evidence"]
                    result=dict(answer=rows[0]["value"] if rows else None,citations=[r["id"] for r in rows],usage={"input_tokens":0,"output_tokens":0})
                elif op=="ask":
                    from trace_mem.providers import ProviderError
                    try:
                        result=local_answer(s.store,p)
                    except ProviderError:
                        return self.reply(503,{"error":"Local model unavailable or invalid output. Check ollama list or use manual preview."})
                elif op in ("pending","approve","reject","propose","correct","history","forget"):
                    source=p.get("source","extension:manual")
                    if source not in ("extension:manual","selection:chatgpt.com","selection:chat.deepseek.com",
                                      "selection:claude.ai","selection:gemini.google.com"):
                        raise ValueError("Unknown source")
                    result=action(s.store,p,[],source=source)
                else:
                    raise ValueError("Unknown owner operation")
            else:
                try:
                    from trace_mem.mcp_server import execute
                except ImportError:
                    return self.reply(503,{"error":"Install requirements-mcp.txt in the bridge Python environment and restart."})
                result=execute(s.store,agent,p["name"],p["arguments"])
            return self.reply(200,result)
        except (ValueError,KeyError,TypeError,OverflowError,RecursionError):
            return self.reply(400,{"error":"Invalid request or conflicting revision. Check the label, date and selected version."})


def serve(root):
    with ThreadingHTTPServer(("127.0.0.1",PORT),Handler) as srv:
        srv.store=open_shared(root)
        srv.keys={c:json.loads((root/(c+".json")).read_bytes())["token"] for c in CLIENTS}
        srv.owner_key=secrets.token_urlsafe(24)
        print("Practice bridge ready. Pair the extension with this session code:",flush=True)
        print(srv.owner_key,flush=True)
        srv.serve_forever()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",type=Path,default=Path.home()/".trace-mem-extension-fictional")
    serve(parser.parse_args().profile)
