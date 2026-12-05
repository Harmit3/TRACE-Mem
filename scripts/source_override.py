"""Test whether paying for an inference and accepting its recommendation should differ."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from scripts.change_localization import git
from scripts.source_interventions import REPOS,collect,source_orders
from scripts.source_utility import evaluate,reward,summarize


def consensus(repo,pkg,row):
    q=git(repo,"show","-s","--format=%s",row["sha"]).strip()
    assert hashlib.sha256(q.encode()).hexdigest()==row["query_hash"]
    tree=git(repo,"ls-tree","-r",row["sha"]+"^1","--",pkg,"src/"+pkg)
    pattern=re.compile(rf"(?:src/)?{pkg}/[^/]+\.py$")
    objects={p:meta.split()[2] for line in tree.splitlines() for meta,p in [line.split("\t",1)]
             if pattern.fullmatch(p)}
    whole,chunk,_=source_orders(repo,objects,q)
    return sum(o.index(row["alternate"])<o.index(row["base"]) for o in (whole,chunk))


def fit_guard(rows):
    counts=[Counter() for _ in range(3)]
    pooled=Counter()
    for r in rows:
        if r["base"]!=r["alternate"]:
            counts[r["votes"]][reward(r)]+=1
            pooled[reward(r)]+=1
    prior={j:(pooled[j]+1)/(pooled.total()+3) for j in (-1,0,1)}
    return [dict(n=c.total(),gain=(c[1]+6*prior[1])/(c.total()+6),
                 harm=(c[-1]+6*prior[-1])/(c.total()+6)) for c in counts]


def compare(rows,guard,ids):
    out={}
    for name in ("accept","preserve","agreement","learned"):
        modified=[]
        missed=prevented=0
        for i,r in enumerate(rows):
            g=guard[r["votes"]]
            use=name=="accept" or (name=="agreement" and r["votes"]==2) or (name=="learned" and g["gain"]>g["harm"])
            if i in ids and not use:
                missed+=reward(r)>0
                prevented+=reward(r)<0
            modified.append(r if use else dict(r,alternate=r["base"]))
        out[name]=dict(**summarize(modified,ids),discarded_gains=missed,prevented_harms=prevented)
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("click_repo","werkzeug_repo","dev","out"):p.add_argument(name,type=Path)
    a=p.parse_args()
    if a.out.exists():p.error("Choose a fresh output")
    dev=json.loads(a.dev.read_text())["rows"]
    for r in dev:r["votes"]=consensus(a.click_repo,"click",r)
    guard=fit_guard(dev[:48])
    REPOS["werkzeug"]="6389612fd1ee1bd93579eed5026e8fd471d04abd"
    test=collect(a.werkzeug_repo,"werkzeug")
    for r in test["rows"]:r["votes"]=consensus(a.werkzeug_repo,"werkzeug",r)
    rows=test["rows"]
    baseline=evaluate(dev,rows)
    result=dict(guard=guard,cal=compare(dev[48:],guard,list(range(len(dev)-48))),transfer=baseline,
                matched=compare(rows,guard,baseline["schedules"]["sequential"]),
                all_calls=compare(rows,guard,list(range(len(rows)))),data=test)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    print(json.dumps(result["matched"]))
