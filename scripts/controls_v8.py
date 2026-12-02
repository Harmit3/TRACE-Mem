"""Independent SQL lookup and integer-minor-unit aggregation on complete fictional records."""
from contextlib import closing
from datetime import date
import json,re,sqlite3
from decimal import Decimal
from scripts.scale_v8 import OLD,OUT,PUBLIC,RUNS,facts,tasks,packet,predict,MODELS,put
from trace_mem.reader_v8 import LOCATION,MONEY,route

def main():
    assert (OUT/"scale-locked.json").is_file()
    result=[]
    for count,horizon,seed in RUNS:
        with closing(sqlite3.connect((OLD/f"{count}-{horizon}-{seed}.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as original, closing(sqlite3.connect(":memory:")) as db:
            db.execute("create table normalized(id integer,slot text,value text,minor integer,item text,obs text,start text,end text)")
            for i,text,observed,start,end in original.execute("select seq,text,observed,effective,ends from events where text is not null"):
                for slot,pattern in LOCATION.items():
                    if m:=pattern.fullmatch(text):
                        db.execute("insert into normalized values(?,?,?,null,null,?,?,?)",(i,slot,m[1],observed,start,end))
                if m:=MONEY.fullmatch(text):
                    amount=int(Decimal(m[3])*100)*(-1 if 'refund' in m[1] else 1)
                    db.execute("insert into normalized values(?,?,?,?,?,?,?,?)",(i,"money",m[2],amount,m[4],observed,start,end))
            special=list(original.execute("SELECT * FROM events WHERE kind!='chat' ORDER BY seq"))
            for task,(q,expected,day) in tasks(special).items():
                clause=" from normalized where slot=? and obs<=? and start<=? and (end is null or end>?)"
                kind=route(q)
                args=(kind,str(day),str(day),str(day))
                if kind=="money":
                    terms=q.lower().partition(" on ")[2].strip("?.").split(" and ")
                    filt=" and ("+" or ".join("(' '||item||' ') like ?" for _ in terms)+")"
                    nums=list(db.execute("select value,sum(minor)"+clause+filt+" group by value",(*args,*["% "+t+" %" for t in terms])))
                    sql=nums[0][0]+f"{Decimal(nums[0][1])/100:.2f}" if len(nums)==1 else None
                else:
                    hits=list(db.execute("select distinct value"+clause,args))
                    sql=hits[0][0] if len(hits)==1 else None
                # Oracle sources are assembled only after the blind lock. Never used in SQL.
                label={"current":"residence","historical":"residence","expenses":"expense","temporary":"visit"}.get(task)
                oracle=[f for f in facts([r for r in special if r[1]==label]) if f.visible_on(day) and f.source.observed_on<=day]
                prompt,_=packet(q,day,oracle,token_budget=1600)
                result.append(dict(seed=seed,task=task,sql=sql,expected=expected,oracle_direct=predict(MODELS[0],prompt,96,None)))
    put(PUBLIC/"controls.json",result)
if __name__=="__main__":main()
