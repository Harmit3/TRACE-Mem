"""One isolated conversational Codex turn through local Ollama and the production MCP bridge."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from scripts.extension_pilot import serving
from trace_mem.practice_v6 import ACTOR,action

def main(model="qwen2.5:7b-instruct-q4_K_M", cycle="v2", scenario="badge"):
    cases={"badge":("archive badge","cayenne","What color is my archive badge?"),
           "workshop":("workshop room","garnet","Which room hosts my workshop?"),
           "binder":("binder label","juniper","What is the label on my binder?")}
    label,value,question=cases[scenario]
    with TemporaryDirectory() as temp:
        base=Path(temp);cfg=base/"config";cfg.mkdir()
        profile=base/"profile";work=base/"empty";work.mkdir()
        if cycle in ("v7","v8","rc"):
            (work/"AGENTS.md").write_text("For questions about personal project facts, call the trace_practice MCP memory_recall tool before answering. Use its label argument. If no authorized evidence is returned, say UNKNOWN.")
        with serving(profile) as store:
            ticket=action(store,dict(op="propose",label=label,date="2025-05-01",text=f"The {label} is {value}.",authorized=True),[])
            store.decide(ticket["proposal_id"],True)
            store.share("codex",label,[store.read(ACTOR,"history",label)["evidence"][0]["id"]])
            if cycle=="direct-v7":
                import asyncio
                from scripts.extension_codex_probe import probe
                project=action(store,dict(op="propose",label="project",date="2025-05-01",text="The fictional project is Nacre.",authorized=True),[])
                store.decide(project["proposal_id"],True)
                store.share("codex","project",[store.read(ACTOR,"history","project")["evidence"][0]["id"]])
                asyncio.run(probe(cfg,profile))
                return
            entry=Path(__file__).resolve().with_name("serve_mcp.py")
            (cfg/"config.toml").write_text("[analytics]\nenabled=false\n[mcp_servers.trace_practice]\ncommand="+json.dumps(sys.executable)+
                ("\nrequired=true" if cycle in ("v7","v8","rc") else "")+"\nargs="+json.dumps(["-I",str(entry),"--bridge",str(profile/"codex.json")])+"\n")
            if cycle in ("v8","rc"):
                with (cfg/"config.toml").open("a") as config:
                    config.write('enabled_tools=["memory_recall"]\n[mcp_servers.trace_practice.tools.memory_recall]\napproval_mode="approve"\n')
            env={k:v for k,v in os.environ.items() if k.upper() in {
                "PATH","SYSTEMROOT","WINDIR","LOCALAPPDATA","APPDATA","TEMP","TMP","USERPROFILE","PATHEXT","COMSPEC"}}
            env["CODEX_HOME"]=str(cfg)
            requested_format="Reply with just the answer." if cycle=="rc" else "Reply with just the color."
            result=subprocess.run([shutil.which("codex"),"exec","--oss","--local-provider","ollama","-m",model,
                    "-s","read-only","--ephemeral","--skip-git-repo-check","--json",
                    f"Call trace_practice memory_recall with label {label}. {question} {requested_format} Use only that MCP tool; do not run commands or inspect files."],
                    cwd=work,env=env,capture_output=True,text=True,timeout=150)
            out=Path("results/universal-"+cycle if cycle in ("v7","v8","rc") else "results/extension-v2")/("codex-turn-"+model.split(":")[0]+("-"+scenario if cycle=="rc" else "")+".txt")
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_text(result.stdout+"\n"+result.stderr,encoding="utf-8")
            print("exit",result.returncode,"events",result.stdout[-1800:],"stderr",result.stderr[-500:])
if __name__=="__main__":main(*sys.argv[1:])
