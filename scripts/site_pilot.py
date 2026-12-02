"""Matched bounded local calls using the production site retrieval and composer."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import perf_counter
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
from trace_mem.shared_bridge import open_shared
from trace_mem.practice_v6 import action,ACTOR
from trace_mem.site_assist import grant,assist

MODELS=("qwen2.5:7b-instruct-q4_K_M","llama3.2:3b","deepseek-r1:1.5b")
ENTRIES=[("allocation","2024-01-01","The allocation was 83 tokens."),("allocation","2025-01-01","The revised allocation is 126 tokens."),
         ("editor","2024-01-01","Our approved editor is Nacre."),("editor proposal","2025-01-01","We considered editor Topaz but declined the switch."),
         ("travel","2025-02-01","Travel to Brindle was a two-day visit only."),("venue","2025-02-04","The venue is Lumen Hall.")]
QUESTIONS=["What is the current allocation in tokens?","What was the original allocation in tokens?","Did we approve the Topaz editor switch?",
           "Was travel to Brindle a permanent move?","Which approved editor are we using?","What is our venue?"]
SCOPE=dict(site="claude.ai",project="rehearsal",date="2026-01-01")
HTTP=build_opener(ProxyHandler({}))

def ollama(path,p):
    req=Request("http://127.0.0.1:11434/api/"+path,json.dumps(p).encode(),{"Content-Type":"application/json"})
    with HTTP.open(req,timeout=120) as res:return json.load(res)

def seed(store):
    labels=set()
    for label,day,val in ENTRIES:
        t=action(store,dict(op="correct" if label in labels else "propose",label=label,date=day,text=val,authorized=True),[])
        store.decide(t["proposal_id"],True)
        labels.add(label)
    for label in labels:
        grant(store,SCOPE|dict(label=label,ids=[r["id"] for r in store.read(ACTOR,"history",label)["evidence"]]))

def predict(model,draft,cap,think):
    req=dict(model=model,stream=False,options=dict(temperature=0,seed=23,num_ctx=4096,num_predict=cap),
             messages=[dict(role="system",content="Use only the given evidence. Give just the name, number, yes, no or UNKNOWN."),dict(role="user",content=draft)])
    if think is not None:req["think"]=think
    start=perf_counter()
    try:
        r=ollama("chat",req)
        return dict(answer=r["message"]["content"],stop=r["done_reason"],input=r["prompt_eval_count"],output=r["eval_count"],
                    thinking_present=bool(r["message"].get("thinking")),ms=round((perf_counter()-start)*1000))
    except (OSError,KeyError) as e:
        return dict(answer="",stop=type(e).__name__,input=None,output=None,ms=round((perf_counter()-start)*1000))

def main():
    rows=[]
    metadata={}
    with TemporaryDirectory() as tmp:
        store=open_shared(Path(tmp)/"practice")
        seed(store)
        for model in MODELS:
            show=ollama("show",dict(model=model))
            controls=show.get("thinking",{})
            metadata[model]=dict(thinking=controls,capabilities=show.get("capabilities"))
            think=False if False in controls.get("values",[]) else None
            for i,q in enumerate(QUESTIONS):
                p=SCOPE|dict(question=q,op="candidates")
                ranked=assist(store,p)["evidence"]
                for enabled in (False,True):
                    draft=assist(store,p|dict(op="compose",ids=[r["id"] for r in ranked] if enabled else []))
                    result=predict(model,draft["draft"],768,think)
                    rows.append(result|dict(model=model,number=i+1,enabled=enabled,bytes=draft["bytes"],labels=[r["label"] for r in draft["evidence"]]))
                    if model==MODELS[-1] and i==0 and enabled:
                        metadata[model]["default_comparison"]={str(cap):predict(model,draft["draft"],cap,None) for cap in (192,768)}
    dest=Path("results/extension-v2")
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"locked.json").write_text(json.dumps(rows))
    keys=json.loads(Path("docs/extension-v2/scoring.json").read_text())
    for row in rows:
        row["correct"]=row["stop"]=="stop" and row["answer"].strip().lower().strip(".! ")==keys[row["number"]-1].lower()
    Path("docs/extension-v2/pilot.json").write_text(json.dumps(dict(models=metadata,rows=rows),indent=2)+"\n")
if __name__=="__main__":main()
