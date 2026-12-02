"""Matched readers on the saved V7 histories. No expected responses enter any reader."""
from contextlib import closing
from datetime import date
from pathlib import Path
from time import perf_counter
import json
import re
import sqlite3
from dataclasses import asdict
from scripts.scale_v7 import RUNS, OUT as OLD
from scripts.site_pilot import MODELS,predict
from scripts.extension_fixtures import put
from trace_mem.time_lab import tasks
from trace_mem.memory import Fact,Source
from trace_mem.context_v7 import packet,respond
from trace_mem.reader_v5 import answer
from trace_mem.reader_v8 import decide
from trace_mem.providers import ProviderConfig,ProviderError
from trace_mem.universal_v5 import NativeProvider

OUT=Path("results/universal-v8")
PUBLIC=Path("research/universal_v8")
ELIGIBLE="events.text IS NOT NULL AND kind!='forget' AND observed<=? AND effective<=? AND (ends IS NULL OR ends>?)"


def facts(rows):
    return [Fact(str(i),"lab","passage",v,Source(date.fromisoformat(o),str(i)),date.fromisoformat(e),
                 date.fromisoformat(end) if end else None) for i,_,v,o,e,end in rows]


def retrieve(db,q,day,mode):
    dates=(str(day),)*3
    if mode=="standard":
        rows=db.execute("SELECT events.* FROM events WHERE "+ELIGIBLE+" ORDER BY seq DESC LIMIT 8",dates)
    else:
        terms=re.findall(r"\w+",q.lower())
        if mode=="trace":
            for pattern,extra in [(r"spend|cost","paid materials supplies"),(r"live","residence live"),(r"visiting","visit visiting")]:
                if re.search(pattern,q,re.I):terms+=extra.split()
        query=" OR ".join('"'+w+'"' for w in sorted(set(terms)) if len(w)>2)
        rows=db.execute("SELECT events.* FROM words JOIN events ON seq=words.rowid WHERE words MATCH ? AND "+ELIGIBLE+" ORDER BY rank,seq DESC LIMIT 8",(query,*dates))
    found=facts(rows)
    payload,records=packet(q,day,found,token_budget=1600)
    ids={r["id"] for r in records}
    return payload,[f for f in found if f.fact_id in ids]


def current(db,day,i):
    rows=facts(db.execute("SELECT events.* FROM events WHERE seq=? AND "+ELIGIBLE,(i,*((str(day),)*3))))
    return rows[0] if rows else None


def native(provider,q,day,selected,mode):
    before=provider.stats()
    start=perf_counter()
    error=None
    try:
        val=answer(provider,q,selected,day,"short").text if mode=="ids" else respond(provider,q,day,selected,budget=2000)[0]
    except ProviderError as e:
        error=str(e);val=None
    after=provider.stats()
    return dict(answer=val,error=error,ms=round((perf_counter()-start)*1000),
                **{k:after[k]-before[k] for k in ("attempts","input_tokens","output_tokens")})


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=NativeProvider(ProviderConfig("ollama",MODELS[0],100,context_tokens=4096,max_output_tokens=192,seed=23,timeout=120),OUT/"scale-reader.sqlite")
    blind=[]
    for count,horizon,seed in RUNS:
        path=OLD/f"{count}-{horizon}-{seed}.sqlite"
        with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
            special=list(db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq"))
            for task,(q,_,day) in tasks(special).items():
                dest=OUT/f"{seed}-{task}.json"
                if dest.exists():
                    blind.extend(json.loads(dest.read_bytes()));continue
                rows=[]
                for mode in ("standard","rag","trace"):
                    payload,selected=retrieve(db,q,day,mode)
                    t=perf_counter()
                    result=decide(q,day,selected,lambda i:current(db,day,i))
                    elapsed=(perf_counter()-t)*1000
                    row=dict(seed=seed,task=task,retrieval=mode,ids=[f.fact_id for f in selected],
                             direct=predict(MODELS[0],payload,96,None),typed=asdict(result),typed_ms=elapsed)
                    if mode=="trace":
                        row["ids_reader"]=native(p,q,day,selected,"ids")
                        row["reasoning"]=native(p,q,day,selected,"reasoning")
                        # Exhaustive database baseline on this read-only snapshot. Iterate
                        # text and time fields only. No source-category filter for answers.
                        start=perf_counter()
                        scope=facts(db.execute("SELECT events.* FROM events WHERE "+ELIGIBLE,(str(day),)*3))
                        byid={f.fact_id:f for f in scope}
                        row["database"]=asdict(decide(q,day,scope,byid.get,exhaustive=True))
                        row["database_ms"]=(perf_counter()-start)*1000
                    rows.append(row)
                put(dest,rows);blind.extend(rows)
                print(seed,task,flush=True)
    put(OUT/"scale-locked.json",blind)
    # Reference IDs are used only after predictions from all four histories are locked.
    results=[]
    for count,horizon,seed in RUNS:
        with closing(sqlite3.connect((OLD/f"{count}-{horizon}-{seed}.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as db:
            special=list(db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq"))
            for task,(q,expected,day) in tasks(special).items():
                kind={"current":"residence","historical":"residence","temporary":"visit","expenses":"expense"}.get(task)
                oracle=[f for f in facts([r for r in special if r[1]==kind]) if f.visible_on(day) and f.source.observed_on<=day]
                diagnostic=decide(q,day,oracle,lambda i:current(db,day,i),exhaustive=True)
                for r in (r for r in blind if r["seed"]==seed and r["task"]==task):
                    gold={f.fact_id for f in oracle}
                    results.append(dict(**r,expected=expected,hit=len(gold.intersection(r["ids"])),gold=len(gold),oracle=asdict(diagnostic)))
    put(PUBLIC/"scale.json",results)

if __name__=="__main__":
    main()
