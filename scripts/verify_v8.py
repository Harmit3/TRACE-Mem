"""Verify locked fictional predictions against the current reader and summarize counts."""
from collections import Counter
from contextlib import closing
from dataclasses import asdict
import json
import sqlite3
from scripts.scale_v8 import OLD, PUBLIC, RUNS, ELIGIBLE, tasks, facts, retrieve, current, put
from trace_mem.reader_v8 import decide

def main():
    data=json.loads((PUBLIC/"scale.json").read_bytes())
    baseline=json.loads(open("research/universal_v7/scale.json").read())
    old={(case["seed"],r["mode"],r["task"]):r for case in baseline for r in case["rows"]}
    groups={}
    for count,horizon,seed in RUNS:
        with closing(sqlite3.connect((OLD/f"{count}-{horizon}-{seed}.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as db:
            questions=tasks(list(db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq")))
            for r in (row for row in data if row["seed"]==seed):
                mode=r["retrieval"]
                q,expected,day=questions[r["task"]]
                _,selected=retrieve(db,q,day,mode)
                assert [f.fact_id for f in selected]==r["ids"]
                typed=decide(q,day,selected,lambda i:current(db,day,i))
                assert json.loads(json.dumps(asdict(typed)))==r["typed"]
                prev=old[(seed,mode,r["task"])]
                g=groups.setdefault(mode,Counter())
                g.update(cases=1,reproduced=int(prev["answer"]==r["direct"]["answer"]),matched_hits=int(prev["hit"]==r["hit"]),
                         gold=r["gold"],hit=r["hit"],typed_exact=int(typed.text==expected),
                         typed_subtotals=int(typed.status=="subtotal"),direct_exact=int(r["direct"]["answer"]==(expected or "UNKNOWN")))
                if mode=="trace":
                    full=facts(db.execute("SELECT events.* FROM events WHERE "+ELIGIBLE,(str(day),)*3))
                    byid={f.fact_id:f for f in full}
                    closed=decide(q,day,full,byid.get,exhaustive=True)
                    assert json.loads(json.dumps(asdict(closed)))==r["database"]
    put(PUBLIC/"summary.json",groups)
if __name__=="__main__":main()
