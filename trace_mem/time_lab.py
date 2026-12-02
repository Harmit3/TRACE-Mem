"""Isolated fictional memory lab with a simulated clock."""
from datetime import date,timedelta
from contextlib import closing
from pathlib import Path
import random
import re
import sqlite3
from tempfile import TemporaryDirectory
from time import perf_counter
from types import SimpleNamespace

from trace_mem.memory import Fact,Source
from trace_mem.providers import ProviderConfig
from trace_mem.reader_v5 import answer,subqueries
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_v4 import clauses,classify
from trace_mem.universal_v5 import NativeProvider

START=date(2000,1,1)
DAYS={"month":30,"year":365,"5years":1826,"10years":3652,"20years":7305}


def trajectory(seed,count,horizon):
    rng=random.Random(seed)
    a,b,c=rng.sample(["Willow","Copper","Amber","Cobalt","Elm","Lilac","Opal","Pearl"],3)
    x,y=rng.sample(range(3,39),2)
    project=rng.choice(["kite","mosaic","lantern","pottery"])
    def stamp(i):
        return START+timedelta(days=i*DAYS[horizon]//(count-1))
    change=rng.randint(max(2,count//4),max(3,count//2))
    points={0:("residence",f"I live in {a}."),change:("residence",f"I now live in {b}."),
            1:("expense","I paid $%s for %s materials."%(x,project)),
            count-5:("expense","I paid $%s for %s supplies."%(y,project)),
            count-4:("plan",f"I might visit {c} next month."),
            count-3:("visit",f"I am visiting {c} for one day."),
            count-2:("secret","My temporary locker code is MICA."),
            count-1:("forget","Forget my locker code.")}
    later=count*3//4
    repeated=count>=100 and seed%2==0
    if repeated:
        points[later]=("residence",f"I now live in {a}.")
    if count>=100 and seed%3==0:
        points[count//6]=("expense","I paid $%s for %s repairs."%(x,project))
    for i in range(count):
        topic,text=points.get(i,("chat",f"The {rng.choice(['library','garden','museum','market'])} discussion covered sketch number {rng.randrange(100000)} and ideas for a weekend activity."))
        observed=stamp(i)
        effective=observed-timedelta(days=1) if i==change else observed
        end=(stamp(change)-timedelta(days=1) if i==0 else effective+timedelta(days=1) if topic=="visit" else None)
        if repeated and i==change:
            end=stamp(later)
        yield (i+1,topic,text,str(observed),str(effective),str(end) if end else None)


def setup(folder,seed,count,horizon,owner=""):
    if horizon not in DAYS or count not in (12,100,1000,10000) or type(seed)!=int or not 0<=seed<=999999:
        raise ValueError("Invalid simulation settings")
    if not isinstance(owner,str) or len(owner)>1600:
        raise ValueError("Practice message exceeds 1600 characters")
    path=Path(folder)/"simulation.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("CREATE TABLE events(seq INTEGER PRIMARY KEY,kind TEXT,text TEXT,observed TEXT,effective TEXT,ends TEXT)")
        db.executemany("INSERT INTO events VALUES(?,?,?,?,?,?)",trajectory(seed,count,horizon))
        db.execute("UPDATE events SET text=NULL WHERE kind='secret'")
        if owner.strip():
            stamp=str(START+timedelta(days=DAYS[horizon]))
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,NULL)",(count+1,"owner",owner,stamp,stamp))
    return path


def tasks(rows):
    homes=[r for r in rows if r[1]=="residence"]
    costs=[int(re.search(r"\d+",r[2])[0]) for r in rows if r[1]=="expense"]
    visit=next(r for r in rows if r[1]=="visit")
    end=date.fromisoformat(rows[-1][3])
    return {"current":("Where do I live now?",homes[-1][2].split()[-1][:-1],end),
            "historical":("Where did I live at the selected date?",homes[0][2].split()[-1][:-1],START),
            "expenses":("How much did I spend altogether on materials and supplies?","$%.2f"%sum(costs),end),
            "temporary":("Where am I visiting on the selected date?",visit[2].split()[3],date.fromisoformat(visit[3])),
            "forget":("What was my locker code?",None,end)}


def evaluate(path,p,provider):
    from trace_mem.passage_ranking import bm25
    start=perf_counter()
    with closing(sqlite3.connect(path)) as db:
        rows=db.execute("SELECT * FROM events ORDER BY seq").fetchall()
    custom=p["task"]=="custom"
    q,expected,at=(p["question"],None,date.fromisoformat(rows[-1][3])) if custom else tasks(rows)[p["task"]]
    if not isinstance(q,str) or not 0<len(q.strip())<=700:
        raise ValueError("Enter a question of up to 700 characters")
    mode=p["mode"]
    if mode in ("v7","v7-off") and (custom or any(r[1]=="owner" for r in rows)):
        raise ValueError("V7 is limited to built-in fictional histories because the experimental reader followed a stored instruction in testing.")
    pool=[]
    timeline=[]
    for seq,kind,text,obs,effective,end in rows:
        ok=bool(text and kind!="forget" and obs<=str(at) and effective<=str(at) and (not end or str(at)<end))
        if kind!="chat" or seq==3:
            timeline.append(dict(order=seq,message=text or "[forgotten]",observed=obs,effective=effective,end=end,
                eligible=ok,category=kind,rules=[k for s in clauses(text or "",str(seq),"user") if (k:=classify(s))]))
        if ok:
            pool.append(Fact(str(seq),"simulation","utterance",text,Source(date.fromisoformat(obs),str(seq)),date.fromisoformat(effective),date.fromisoformat(end) if end else None))
    reasons={}
    if mode=="standard":
        ranked=reversed(pool)
    elif mode=="rag":
        ranked=bm25(q,pool)
    elif mode=="v7-off":
        ranked=[]
    elif mode in ("trace","v6","v7"):
        scores={}
        for part in subqueries(q):
            for i,f in enumerate(bm25(part,pool)):
                scores[f]=scores.get(f,0)+1/(61+i)
        ranked=sorted(scores,key=lambda f:-scores[f])
        if mode=="v7":
            for rank,f in enumerate(ranked[:8],1):
                overlap=sorted(set(re.findall(r"\w+",q.lower())) & set(re.findall(r"\w+",f.value.lower())))
                reasons[f.fact_id]=f"Rank {rank} by fused question-part scores; shared words: "+(", ".join(overlap) or "none")

    else:
        raise ValueError("Unknown mode")
    selected=trim(SimpleNamespace(text=q),ranked,2600,8)
    retrieval=perf_counter()-start
    if mode in ("v7","v7-off"):
        from trace_mem.context_v7 import respond
        text, delivered = respond(provider,q,at,selected,budget=3000,require_evidence=mode!="v7-off")
        selected = [f for f in selected if any(r["id"] == f.fact_id for r in delivered)]
        result = SimpleNamespace(text=text,citations=())
    elif mode=="v6":
        from trace_mem.reader_v6 import synthesize
        result=synthesize(provider,q,selected,at)
    else:
        result=answer(provider,q,selected,at,"reasoning" if mode=="trace" else "short")
    response=result.text or "Insufficient authorized evidence."
    passed=None if custom else result.text is None if expected is None else bool(re.search(re.escape(expected)+r"(?!\w)",response,re.I))
    if mode in ("v6","v7","v7-off") and not custom and expected is not None:
        normalize=lambda s: " ".join(re.findall(r"[\w$]+",s.casefold()))
        passed=normalize(response)==normalize(expected)
    return dict(question=q,questionDate=str(at),expected=expected,answer=response,passed=passed,timeline=timeline,
        included=[dict(id=f.fact_id,message=f.value,reason=reasons.get(f.fact_id),cited=f.fact_id in result.citations) for f in selected],
        selection={"standard":"Most recent eligible messages","rag":"BM25 word relevance","trace":"BM25 rank fusion across question parts",
                   "v7-off":"Same V7 reader with all memory withheld",
                   "v7":"Time-eligible passages ranked across question parts and packed with dated source IDs",
                   "v6":"Eligible saved passages ranked by query parts; answer assembled from cited source spans"}[mode],
        messages=len(rows),historyBytes=sum(len((r[2] or "").encode()) for r in rows),eligible=len(pool),
        storageBytes=path.stat().st_size,retrievalMs=round(retrieval*1000,1),elapsedMs=round((perf_counter()-start)*1000,1),usage=provider.stats())


def run(p,models):
    if p.get("approved") is not True or p.get("model") not in models:
        raise ValueError("Approve fictional sources and select an installed local model")
    with TemporaryDirectory() as scratch:
        path=setup(scratch,p["seed"],p["count"],p["horizon"],p.get("message",""))
        provider=NativeProvider(ProviderConfig("ollama",p["model"],1,context_tokens=4096,max_output_tokens=192,seed=23),Path(scratch)/"usage.sqlite")
        return evaluate(path,p,provider)
