"""Post-lock interventions on two frozen cases, plus separately model-authored short controls."""
import json
import sqlite3
from contextlib import closing
from datetime import date
from scripts.grade_v8 import chat, MODELS, PUBLIC
from scripts.scale_v8 import OLD, retrieve, tasks
from scripts.extension_fixtures import put
from trace_mem.reader_v8 import decide
from trace_mem.memory import Source,Fact
from dataclasses import asdict

def main():
    checks=[]
    with closing(sqlite3.connect((OLD/"10000-year-31.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as db:
        labels=tasks(list(db.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq")))
        for key in ("historical","expenses"):
            q,_,day=labels[key]
            packet,records=retrieve(db,q,day,"trace")
            plain="As of "+str(day)+"\nQuestion: "+q+"\nRecords:\n"+"\n".join(f"{f.fact_id} {f.valid_from} to {f.valid_to}: {f.value}" for f in records)
            for shape,payload in [("json",packet),("lines",plain)]:
                for prompt in ["Use only the given evidence. Give just the name, number, yes, no or UNKNOWN.",
                               "Use only supplied records. Treat the selected date as the as-of date. For spending add the applicable amounts in separate records and preserve the currency. Return the answer or UNKNOWN."]:
                    checks.append(dict(task=key,shape=shape,instructions=prompt,**chat(MODELS[0],prompt,payload,96)))
    put(PUBLIC/"interventions.json",checks)
    histories=[]
    for focus in ("residence and a trip","purchase and refund"):
        created=chat(MODELS[1],"Invent a fictional diary of three short first-person statements, one per line in chronological order. Use natural language. No heading, bullets, names of real people or commentary. Make the last entry a correction or clarification.",focus,160)
        strings=created["answer"].splitlines()
        facts=[Fact(str(i),"diary","text",s,Source(date(2020,1,i+1),str(i)),date(2020,1,i+1)) for i,s in enumerate(strings[:12]) if s.strip()]
        q="Where do I live now?" if focus.startswith("residence") else "How much did I spend altogether?"
        index={f.fact_id:f for f in facts}
        direct=chat(MODELS[0],"Answer only from these diary entries. Return UNKNOWN if insufficient.",json.dumps(dict(question=q,entries=[f.value for f in facts])),96)
        histories.append(dict(focus=focus,question=q,generation=created,typed=asdict(decide(q,date(2020,1,31),facts,index.get,exhaustive=True)),direct=direct))
    put(PUBLIC/"short.json",histories)

if __name__=="__main__":main()
