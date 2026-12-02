"""Invoke an MCP tool through the installed Codex app-server without a model turn."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from scripts.extension_pilot import OUT, serving

async def probe(folder, profile=None):
    profile=Path(profile or OUT/"profiles/owner").resolve()
    folder=Path(folder)
    cli=shutil.which("codex")
    if not cli:
        raise RuntimeError("Codex CLI unavailable")
    entry=Path(__file__).resolve().with_name("serve_mcp.py")
    env={k:v for k,v in os.environ.items() if k.upper() in {
        "PATH","SYSTEMROOT","WINDIR","LOCALAPPDATA","APPDATA","TEMP","TMP","USERPROFILE","PATHEXT","COMSPEC"}}
    # Use the vendor's documented configuration directory for an isolated test account.
    env["CODEX_HOME"]=str(folder)
    config=folder/"config.toml"
    config.write_text("model_provider = 'ollama'\nmodel = 'qwen2.5:7b-instruct-q4_K_M'\n[analytics]\nenabled=false\n"
        +"[mcp_servers.trace_practice]\ncommand="+json.dumps(sys.executable)+"\nargs="+
        json.dumps(["-I",str(entry),"--bridge",str(profile/"codex.json")])+"\n")
    proc=await asyncio.create_subprocess_exec(cli,"app-server","--stdio",cwd=folder,env=env,
        stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
    async def send(msg):
        proc.stdin.write((json.dumps(msg)+"\n").encode())
        await proc.stdin.drain()
    async def request(i,method,params):
        await send(dict(id=i,method=method,params=params))
        while line:=await proc.stdout.readline():
            res=json.loads(line)
            if res.get("id")==i:
                if "error" in res:
                    raise ValueError(str(res["error"])[:350])
                return res["result"]
        raise RuntimeError("App-server exited")
    try:
        async with asyncio.timeout(70):
            await request(1,"initialize",dict(clientInfo=dict(name="trace_ext_test",version="1"),capabilities=dict(experimentalApi=True)))
            await send({"method":"initialized"})
            thread=await request(2,"thread/start",dict(cwd=str(folder),ephemeral=True,sandbox="read-only",modelProvider="ollama"))
            tid=thread["thread"]["id"]
            for i,(label,expected) in enumerate([("project",1),("visit",0)],3):
                result=await request(i,"mcpServer/tool/call",dict(threadId=tid,server="trace_practice",tool="memory_recall",
                    arguments={"label":label}))
                def find(x):
                    if isinstance(x,dict):
                        if "evidence" in x: return x["evidence"]
                        for v in x.values():
                            found=find(v)
                            if found is not None:return found
                    if isinstance(x,list):
                        for v in x:
                            found=find(v)
                            if found is not None:return found
                    if isinstance(x,str) and x.startswith("{"):
                        return find(json.loads(x))
                    return None
                rows=find(result)
                if rows is None or len(rows)!=expected:raise ValueError("Unexpected MCP output fields: "+str(list(result)))
            print("PASS real Codex app-server read approved project and returned no accessible visit; zero model turns.")
    finally:
        if proc.returncode is None: proc.terminate()
        await proc.wait()

if __name__=="__main__":
    with TemporaryDirectory() as tmp,serving(OUT/"profiles/owner"):
        asyncio.run(probe(tmp))
