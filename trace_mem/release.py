"""One loopback service for the Windows RC desk, extension and scoped MCP clients."""
import argparse
from contextlib import contextmanager
from datetime import date, datetime
from http.server import ThreadingHTTPServer
import json
from importlib.util import find_spec
from pathlib import Path
import re
import secrets
import shutil
import socket
from tempfile import TemporaryDirectory
from threading import RLock, Thread
from urllib.request import build_opener, ProxyHandler
import webbrowser

from .shared_bridge import Handler, PORT, CLIENTS, open_shared, NoRedirect
from .practice_v6 import ACTOR, action
from .sealed_practice import migrate, NAME
from .site_assist import tokens
from .workspace import generate, server as lab_server
from .workspace_chat import discover
from .workspace_types import evidence_value

UI = Path(__file__).with_name("workspace_web")
DEFAULT = Path.home() / ".trace-mem-rc-fictional"
MARKER = "rc-fictional-profile"


def create_profile(root, backup=None):
    with TemporaryDirectory(dir=root.parent) as tmp:
        staged=Path(tmp)/"sealed"
        if backup is None:
            seed=Path(tmp)/"empty"
            open_shared(seed)
            migrate(seed,staged)
        else:
            migrate(backup,staged,recover=True)
        (staged/MARKER).touch()
        (staged/".gitignore").write_text("*\n",encoding="ascii")
        staged.rename(root)


def profile(root):
    if not root.exists():
        create_profile(root)
    if not (root/MARKER).is_file() or not (root/NAME).is_file():
        raise ValueError("Choose a new folder or a protected RC fictional profile.")
    return open_shared(root,release=True)


def effective_day(question, selected):
    explicit=re.findall(r"\b(?:as of|on) (\d{4}-\d{2}-\d{2}|[A-Za-z]+ \d{1,2}, \d{4})\b",question,re.I)
    if len(explicit)>1:
        raise ValueError("Choose a single effective date.")
    if explicit:
        value=explicit[0]
        return date.fromisoformat(value) if value[0].isdigit() else datetime.strptime(value,"%B %d, %Y").date()
    return date.fromisoformat(selected)


def lookup(store, question, day):
    terms=tokens(question)
    # Expand only the search terms. A match returns source wording for inspection.
    for pattern,aliases in [(r"\b(?:live|lived|home|residence)\b",{"residence","home"}),
                            (r"\b(?:employer|workplace|employed)\b",{"employer","employment","job"}),
                            (r"\b(?:trip|visit|visited|visiting)\b",{"visit","travel"})]:
        if re.search(pattern,question,re.I):terms.update(aliases)
    with store.transaction() as db:
        rows=db.execute("SELECT f.* FROM facts f JOIN grants g ON f.label=g.label WHERE g.agent=? AND g.can_read=1 AND (g.history=1 OR ?=?) AND f.start<=? AND (f.end IS NULL OR f.end>?) ORDER BY f.start DESC,f.id",
                        (ACTOR,day,date.today().isoformat(),day,day)).fetchall()
        scored=[(len(terms & tokens(r["label"])),dict(r)) for r in rows]
    return [r for score,r in sorted(scored,key=lambda pair:-pair[0]) if score][:6]


def dispatch(host,p):
    op=p.get("op")
    if op=="status":
        return dict(models=discover(host.opener),protected=True,mcp_ready=find_spec("mcp") is not None,lab=host.lab,date=date.today().isoformat())
    if op=="pair":
        return dict(code=host.owner_key)
    if op=="share":
        return host.store.share(p["client"],p["label"],p["ids"])
    if op=="backup":
        name="snapshot-"+secrets.token_hex(5)+".dpapi"
        shutil.copyfile(host.root/NAME,host.root/name)
        return dict(backup=name)
    if op=="restore":
        name=p.get("backup","")
        if not re.fullmatch(r"snapshot-[a-f0-9]{10}\.dpapi",name):
            raise ValueError("Enter an RC backup name.")
        dest=host.root.with_name(host.root.name+"-restored-"+secrets.token_hex(4))
        create_profile(dest,host.root/name)
        return dict(restored=str(dest))
    if op=="chat":
        q=p["question"].strip()
        day=effective_day(q,p["date"])
        if not 0<len(q)<=700 or day>date.today():
            raise ValueError("Enter a question and a valid effective date.")
        if p.get("memory") is True:
            evidence=lookup(host.store,q,day.isoformat())
            if p.get("use_values") is True and evidence:
                # Reuse the beta grammar, and restrict model-bound strings to numeric
                # and date slots. Display all other approved quotations locally.
                if all(r["label"] not in ("residence","job","education") and evidence_value(r["label"],r["value"]) for r in evidence):
                    if p["model"] not in discover(host.opener):
                        raise ValueError("Choose an installed model.")
                    if lookup(host.store,q,day.isoformat()) != evidence:
                        raise ValueError("Evidence changed. Review again.")
                    values=[{"slot":r["label"],"value":r["value"],"effective":date.fromisoformat(r["start"]).isoformat()} for r in evidence]
                    return dict(answer=generate(p["model"],q,values,day),evidence=evidence,
                                reason="Approved numeric or date fields supplied to the selected local model.")
            return dict(answer="Reviewed records matching your question." if evidence else "No matching approved label for this date.",
                        reason=f"Approved label matched a question term or supported synonym and was effective on {day}.",evidence=evidence)
        if p["model"] not in discover(host.opener):
            raise ValueError("Start Ollama and select an installed model.")
        return dict(answer=generate(p["model"],q,[],day),evidence=[],reason="Local generation with memory off.")
    if op in ("pending","approve","reject","propose","correct","forget","history"):
        return action(host.store,p,[],source="practice:owner",kind=p.get("kind","permanent"),expires=p.get("expires"))
    raise ValueError("Unsupported operation.")


class Desk(Handler):
    def do_GET(self):
        if self.headers.get("Host")!=f"127.0.0.1:{self.server.server_port}":
            return self.reply(403,{"error":"Invalid host"})
        files={"/":("release.html","text/html"),"/release.js":("release.js","text/javascript"),"/release.css":("release.css","text/css")}
        if self.path not in files:
            return self.reply(404,{})
        name,kind=files[self.path]
        data=(UI/name).read_bytes()
        self.send_response(200)
        for key,val in {"Content-Type":kind+"; charset=utf-8","Content-Length":str(len(data)),"Cache-Control":"no-store","Referrer-Policy":"no-referrer","X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'","X-Frame-Options":"DENY"}.items():
            self.send_header(key,val)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        with self.server.operation_lock:
            if self.path!="/desk":
                return super().do_POST()
            host=f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host")!=host or self.headers.get("Origin")!="http://"+host or not secrets.compare_digest(self.headers.get("Authorization","").encode(),("Bearer "+self.server.desk_key).encode()):
                return self.reply(403,{"error":"Open the desk from the launcher."})
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=8192 or self.headers.get("Content-Type")!="application/json":
                    raise ValueError("Expected a bounded JSON request.")
                p=json.loads(self.rfile.read(size))
                if not isinstance(p,dict):
                    raise ValueError("Expected an object.")
                return self.reply(200,dispatch(self.server,p))
            except (ValueError,KeyError,TypeError,OSError,AttributeError):
                return self.reply(400,{"error":"Check the label, date, selection, model or backup. Refresh pending changes before retrying."})


class DeskServer(ThreadingHTTPServer):
    allow_reuse_address = False
    allow_reuse_port = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


@contextmanager
def running(root,port=PORT):
    with DeskServer(("127.0.0.1",port),Desk) as host, TemporaryDirectory() as tmp, lab_server(Path(tmp)/"lab.json",0) as lab:
        host.release_desk=True
        host.root=root
        host.store=profile(root)
        host.operation_lock=RLock()
        host.owner_key=secrets.token_urlsafe(24)
        host.desk_key=secrets.token_urlsafe(32)
        host.keys={c:json.loads((root/(c+".json")).read_bytes())["token"] for c in CLIENTS}
        host.opener=build_opener(ProxyHandler({}),NoRedirect())
        lab.memory_lab=True
        host.lab=f"http://127.0.0.1:{lab.server_port}/lab"
        worker=Thread(target=lab.serve_forever,daemon=True)
        worker.start()
        try:
            yield host
        finally:
            lab.shutdown()
            worker.join()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",type=Path,default=DEFAULT)
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--standalone", action="store_true",
                        help="Open a desk on an available loopback port for practice without extension or MCP pairing.")
    args=parser.parse_args()
    try:
        with running(args.profile.resolve(), 0 if args.standalone else PORT) as host:
            url=f"http://127.0.0.1:{host.server_port}/#{host.desk_key}"
            print("Open this private session link locally:",url,flush=True)
            if not args.no_browser:webbrowser.open(url)
            host.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError,OSError) as exc:
        parser.exit(1,f"Could not start the protected desk. Close any existing bridge and check the profile folder. {exc}\n")

if __name__=="__main__":main()
