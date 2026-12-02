"""Small release engineering pilot over fictional records and installed local models."""
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from scripts.site_pilot import MODELS,ollama,predict
from scripts.evaluate_universal_v5 import resource_sample
from trace_mem.release import profile,lookup
from trace_mem.practice_v6 import action
from trace_mem.sealed_practice import NAME

def main():
    with TemporaryDirectory() as tmp:
        root=Path(tmp)/"fiction";store=profile(root)
        start=perf_counter()
        for i in range(128):
            t=action(store,dict(op="propose",label=f"folio {i}",date="2024-02-01",text=f"The folio marker is stone {i}.",authorized=True),[])
            store.decide(t["proposal_id"],True)
        ingest=perf_counter()-start
        start=perf_counter();store=profile(root)
        found=sum(any(r["value"]==f"The folio marker is stone {i}." for r in lookup(store,f"folio {i}",str(date.today()))) for i in range(128))
        scale=dict(records=128,retrieved_after_reopen=found,bytes=(root/NAME).stat().st_size,ingestion_s=ingest,lookup128_s=perf_counter()-start,sample=resource_sample())
    from urllib.request import urlopen
    with urlopen("http://127.0.0.1:11434/api/tags",timeout=5) as res:models=json.load(res)["models"]
    evidence="2024-02-01: the trial material was flax. 2025-03-01: the approved replacement was jute. The proposed switch to hemp was declined."
    questions=[("Which material was originally used?","flax"),("Which replacement was approved?","jute"),("Was hemp approved?","no")]
    rows=[]
    for model in MODELS:
        for q,expected in questions:
            cap=768 if model==MODELS[-1] else 192
            r=predict(model,evidence+"\nQuestion: "+q,cap,None)
            rows.append(dict(model=model,cap=cap,question=q,expected=expected,correct=r["stop"]=="stop" and r["answer"].strip(". \n").lower()==expected,**r))
    out=dict(scale=scale,models={r["name"]:r["digest"] for r in models if r["name"] in MODELS},evidence=evidence,rows=rows)
    Path("research/universal_rc/pilot.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()
