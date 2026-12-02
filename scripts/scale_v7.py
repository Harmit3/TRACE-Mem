"""Checkpointed fictional FTS experiment with a common bounded local reader."""
from contextlib import closing
from datetime import date
from itertools import islice
from pathlib import Path
from time import perf_counter
import json,re,sqlite3
from tokenizers import Tokenizer
from trace_mem.time_lab import trajectory,tasks
from trace_mem.memory import Fact,Source
from trace_mem.context_v7 import packet
from scripts.site_pilot import predict,MODELS
from scripts.extension_fixtures import put
from scripts.evaluate_universal_v5 import resource_sample

OUT=Path("results/universal-v7/scale")
RUNS=[(10000,"year",31),(50000,"5years",42),(100000,"10years",53),(100000,"20years",64)]

def ingest(db,count,horizon,seed,tokenizer):
    db.executescript("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,kind,text,observed,effective,ends);"
                     "CREATE VIRTUAL TABLE IF NOT EXISTS words USING fts5(text);"
                     "CREATE TABLE IF NOT EXISTS chunks(tokens INTEGER,ms REAL)")
    pos=db.execute("SELECT count(*) FROM events").fetchone()[0]
    stream=islice(trajectory(seed,count,horizon),pos,None)
    while True:
        t=perf_counter();batch=list(islice(stream,1000))
        if not batch:break
        batch=[(i,k,None if k=="secret" else v,o,e,end) for i,k,v,o,e,end in batch]
        docs=[r[2] or "" for r in batch]
        tokens=sum(len(x.ids) for x in tokenizer.encode_batch(docs,add_special_tokens=False))
        with db:
            db.executemany("INSERT INTO events VALUES(?,?,?,?,?,?)",batch)
            db.executemany("INSERT INTO words(rowid,text) VALUES(?,?)",[(r[0],r[2]) for r in batch if r[2] and r[1]!="forget"])
            db.execute("INSERT INTO chunks VALUES(?,?)",(tokens,(perf_counter()-t)*1000))

def recount(db, tokenizer):
    cursor = db.execute("SELECT coalesce(text,'') FROM events ORDER BY seq")
    total = 0
    while batch := cursor.fetchmany(1000):
        total += sum(len(row.ids) for row in tokenizer.encode_batch([r[0] for r in batch], add_special_tokens=False))
    return total


def main():
    tokenizer=Tokenizer.from_file(str(next((Path.home()/".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots").glob("*/tokenizer.json"))))
    tokenizer.no_padding()
    tokenizer.no_truncation()
    OUT.mkdir(parents=True,exist_ok=True)
    result=[]
    for count,horizon,seed in RUNS:
        path=OUT/f"{count}-{horizon}-{seed}.sqlite";dest=path.with_suffix(".json")
        if dest.exists():
            report=json.loads(dest.read_bytes())
            if report.get("tokenizer_padding") != "disabled":
                with closing(sqlite3.connect(path)) as db:
                    report["wordpiece_tokens"]=recount(db,tokenizer)
                report["tokenizer_padding"]="disabled"
                put(dest,report)
            result.append(report)
            continue
        with closing(sqlite3.connect(path)) as db:
            ingest(db,count,horizon,seed,tokenizer)
            special=db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq").fetchall()
            checks=tasks(special);rows=[]
            for task,(q,expected,at) in checks.items():
                for mode in ("standard","rag","trace"):
                    start=perf_counter()
                    cond="text IS NOT NULL AND kind!='forget' AND observed<=? AND effective<=? AND (ends IS NULL OR ends>?)"
                    if mode=="standard":
                        hits=db.execute("SELECT * FROM events WHERE "+cond+" ORDER BY seq DESC LIMIT 8",(str(at),)*3).fetchall()
                    else:
                        terms=re.findall(r"\w+",q.lower())
                        if mode=="trace":
                            for pattern,extra in [(r"spend|cost","paid materials supplies"),(r"live","residence live"),(r"visiting","visit visiting")]:
                                if re.search(pattern,q,re.I):terms+=extra.split()
                        query=" OR ".join('"'+w+'"' for w in set(terms) if len(w)>2)
                        hits=db.execute("SELECT events.* FROM words JOIN events ON seq=words.rowid WHERE words MATCH ? AND "+
                                        cond.replace("text IS","events.text IS")+" ORDER BY rank,seq DESC LIMIT 8",(query,*((str(at),)*3))).fetchall()
                    facts=[Fact(str(i),"lab","passage",v,Source(date.fromisoformat(o),str(i)),date.fromisoformat(e),
                                date.fromisoformat(end) if end else None) for i,k,v,o,e,end in hits]
                    payload,selected=packet(q,at,facts,token_budget=1600)
                    selected_ids={int(r["id"]) for r in selected}
                    kinds={"current":"residence","historical":"residence","temporary":"visit","expenses":"expense"}
                    gold={r[0] for r in special if r[1]==kinds.get(task) and r[3]<=str(at) and r[4]<=str(at) and (not r[5] or r[5]>str(at))}
                    retrieval_ms=(perf_counter()-start)*1000
                    answer=predict(MODELS[0],payload,96,None)
                    text=answer["answer"].strip().lower().strip(".")
                    correct=text==(expected or "UNKNOWN").lower()
                    if task=="expenses":
                        nums=re.fullmatch(r"\$?(\d+(?:\.\d+)?)",text)
                        correct=bool(nums and float(nums[1])==float(expected[1:]))
                    rows.append(dict(task=task,mode=mode,correct=correct and answer["stop"]=="stop",expected=expected,**answer,
                                     hit=len(gold&selected_ids),gold=len(gold),retrieval_ms=round(retrieval_ms,2)))
            tokens,ms=db.execute("SELECT sum(tokens),sum(ms) FROM chunks").fetchone()
            report=dict(messages=count,horizon=horizon,seed=seed,wordpiece_tokens=tokens,tokenizer_padding="disabled",ingest_ms=round(ms),bytes=path.stat().st_size,
                        resources=resource_sample(),rows=rows)
            put(dest,report);result.append(report);print(count,horizon,flush=True)
    put(Path("research/universal_v7/scale.json"),result)
if __name__=="__main__":main()
