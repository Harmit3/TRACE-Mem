"""Prepare V8 development disagreements for actual independent review without using judge verdicts."""
from pathlib import Path
import json
import sqlite3
from contextlib import closing
from scripts.rc_review import write,blind
from scripts.scale_v8 import OLD,PUBLIC,RUNS,retrieve,tasks

def main():
    out=Path("results/universal-rc/v8-review")
    out.mkdir(parents=True,exist_ok=False)
    rows=json.loads((PUBLIC/"scale.json").read_bytes())
    inputs=[];predictions=[];keys=[]
    for count,horizon,seed in RUNS:
        with closing(sqlite3.connect((OLD/f"{count}-{horizon}-{seed}.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as db:
            qs=tasks(list(db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq")))
            for r in (r for r in rows if r["retrieval"]=="trace" and r["seed"]==seed):
                q,expected,day=qs[r["task"]]
                payload,selected=retrieve(db,q,day,"trace")
                assert [f.fact_id for f in selected]==r["ids"]
                identity=dict(history=str(seed),question_id=r["task"])
                inputs.append(dict(**identity,question=q,authorized_context=json.loads(payload)))
                keys.append(dict(**identity,expected=expected))
                arms={"direct":r["direct"]["answer"],"ids":r["ids_reader"]["answer"],"reasoning":r["reasoning"]["answer"],
                      "hybrid":r["ids_reader"]["answer"] if r["typed"]["status"]=="unsupported" else r["typed"]["text"]}
                for arm,answer in arms.items():predictions.append(dict(**identity,arm=arm,answer=answer or "UNKNOWN"))
    write(out/"inputs.jsonl",inputs);write(out/"predictions.jsonl",predictions);write(out/"keys.jsonl",keys)
    blind(out/"inputs.jsonl",out/"predictions.jsonl",out/"blind")
    print("Prepared",len(predictions),"blinded fictional predictions per reviewer; no scores assigned.")
if __name__=="__main__":main()
