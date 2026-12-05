"""Freeze prospective scheduling inputs separately from grading seven Memora personas."""
import argparse
from collections import Counter
from math import log1p
from pathlib import Path
import json
import random

import numpy as np
from sklearn.preprocessing import StandardScaler

from scripts.change_utility import causal_allocation
from scripts.memora_seven import PERSONAS, ROOT, digest, rubric, save, selectors
from scripts.source_interventions import bm25, rank, rr, tokenize
from scripts.source_utility import head, reward
from trace_mem.data.memora import replay
from trace_mem.memora_benchmark import questions


def project(history):
    events=[e for e in replay(history) if e.role=="user"]
    docs=[tokenize(e.message) for e in events]
    whole=[Counter(t) for t in docs]
    chunks=[(i,Counter(t[n:n+40])) for i,t in enumerate(docs) for n in range(0,len(t),40)]
    result=[]
    for q in questions(rubric(history),selectors(rubric(history))):
        ids=[i for i,e in enumerate(events) if e.observed_on<=q.as_of]
        visible=set(ids)
        query=tokenize(q.text)
        vals=dict(zip(ids,bm25([whole[i] for i in ids],query)))
        subset=[(i,c) for i,c in chunks if i in visible]
        best=dict.fromkeys(ids,0.)
        for (i,_),v in zip(subset,bm25([c for _,c in subset],query)):
            best[i]=max(best[i],v)
        orders=[rank(vals),rank(best),list(reversed(ids))]
        scores=rr(orders)
        first,second=rank(scores)[:2]
        lexical=orders[0]
        gap=(vals[lexical[0]]-vals[lexical[1]])/max(vals[lexical[0]],1e-9)
        result.append(([scores[first]-scores[second],*[int(first==o[0]) for o in orders],
                        log1p(len(query))],gap))
    return result


def schedules(repo):
    dev=json.loads((ROOT/"research/source_interventions/click.json").read_bytes())["rows"]
    tr,cal=dev[:48],dev[48:]
    scaler=StandardScaler().fit([r["features"] for r in tr])
    x,xc=[scaler.transform([r["features"] for r in part]) for part in (tr,cal)]
    out={}
    for name in PERSONAS:
        features=project(repo/"data/weekly"/name)
        xt=scaler.transform([f for f,_ in features])
        probs=[]
        for sign in [1,-1]:
            y,yc=[np.array([int(reward(r)==sign) for r in part]) for part in (tr,cal)]
            cp,_,p=head(x,y,xc,yc,xt)
            probs.append((cp,p))
        def ev(j):
            g,h=probs[0][j],probs[1][j]
            return (g-h)/np.maximum(1,g+h)
        ids=list(range(len(features)))
        k=len(ids)//3
        out[name]=dict(zero=[],all=ids,earliest=ids[:k],random=random.Random(73).sample(ids,k),
                       margin=sorted(ids,key=lambda i:features[i][1])[:k],
                       learned=causal_allocation(ev(1),np.quantile(ev(0),2/3),k))
    return out


def adjudicate(schedule_path,results_path):
    schedule=json.loads(schedule_path.read_bytes())
    outcomes=json.loads(results_path.read_bytes())["personas"]
    out={}
    for name in PERSONAS:
        arms=outcomes[name]["arms"]
        base,alt=[np.asarray(arms[a]["scores"]) for a in ("bm25_first","v5")]
        out[name]={}
        for rule,ids in schedule[name].items():
            keep=np.isin(np.arange(len(base)),ids)
            scores=np.where(keep,alt,base)
            out[name][rule]=dict(fama=float(scores.mean()),calls=int(keep.sum()),
                                 gains=int((scores>base).sum()),harms=int((scores<base).sum()))
    return dict(schedule_sha256=digest(schedule_path),results_sha256=digest(results_path),personas=out)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["schedule","score"])
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--results",type=Path)
    a=p.parse_args()
    result=schedules(a.input) if a.mode=="schedule" else adjudicate(a.input,a.results)
    save(a.output,result)
