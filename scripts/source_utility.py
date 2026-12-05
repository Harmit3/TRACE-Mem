"""Fit gain/harm probabilities and replay strictly budgeted selection policies."""
import argparse
import json
from pathlib import Path
import random

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

from scripts.change_utility import causal_allocation


def reward(r):
    return int(r["alternate"] in r["gold"])-int(r["base"] in r["gold"])


def cache_reward(r, following):
    return int(r["alternate"] in following["gold"])-int(r["base"] in following["gold"])


def head(x,y,xc,yc,xt):
    if len(set(y))<2:
        prior=(sum(y)+1)/(len(y)+2)
        cal=np.full(len(xc),logit(prior))
        test=np.full(len(xt),logit(prior))
    else:
        m=LogisticRegression(C=1,random_state=73).fit(x,y)
        cal,test=m.decision_function(xc),m.decision_function(xt)
    shift=brentq(lambda s:sum(expit(cal+s))-sum(yc)+2*expit(s)-1,-30,30)
    return expit(cal+shift),expit(test),expit(test+shift)


def interval(d):
    rng=random.Random(73)
    w=min(5,len(d))
    samples=[]
    for _ in range(2000):
        chosen=[]
        while len(chosen)<len(d):
            i=rng.randrange(len(d)-w+1)
            chosen+=d[i:i+w]
        samples.append(np.mean(chosen[:len(d)]))
    return np.quantile(samples,[.025,.975]).tolist()


def summarize(rows,selected):
    ids=set(selected)
    paths=[r["alternate"] if i in ids else r["base"] for i,r in enumerate(rows)]
    correct=sum(p in r["gold"] for p,r in zip(paths,rows))
    hits=sum(p in r["gold"] for p,r in zip(paths,rows[1:]))
    calls=[rows[i] for i in ids]
    return dict(calls=len(calls),correct=correct,next_hits=hits,combined=correct+.25*hits,
                gains=sum(reward(r)>0 for r in calls),harms=sum(reward(r)<0 for r in calls),
                input=sum(r.get("input",0) for r in calls),output=sum(r.get("output",0) for r in calls),
                seconds=sum(r["seconds"] for r in calls))


def evaluate(dev,rows):
    tr,cal=dev[:48],dev[48:72]
    if not cal:raise ValueError("Insufficient development examples for separate calibration")
    scaler=StandardScaler().fit([r["features"] for r in tr])
    x,xc,xt=[scaler.transform([r["features"] for r in part]) for part in (tr,cal,rows)]
    calibration={}
    probs={}
    for name,sign in [("gain",1),("harm",-1)]:
        y,yc,yt=[np.array([int(reward(r)==sign) for r in part]) for part in (tr,cal,rows)]
        cp,raw,p=head(x,y,xc,yc,xt)
        probs[name]=(cp,p)
        prior=(sum(yc)+1)/(len(yc)+2)
        calibration[name]=dict(observed=int(sum(yt)),mean_prediction=float(np.mean(p)),
                               raw_brier=float(np.mean((raw-yt)**2)),brier=float(np.mean((p-yt)**2)),
                               prevalence_brier=float(np.mean((prior-yt)**2)))
    def signed(i):
        g,h=probs["gain"][i],probs["harm"][i]
        return (g-h)/np.maximum(1,g+h)
    cc,ev=signed(0),signed(1)
    downstream=Ridge(alpha=10).fit(x[:-1],[cache_reward(a,b) for a,b in zip(tr,tr[1:])])
    future=ev+.25*downstream.predict(xt)
    k=len(rows)//3
    ids=list(range(len(rows)))
    schedules=dict(zero=[],all=ids,random=random.Random(73).sample(ids,k),earliest=ids[:k],
                   margin=sorted(ids,key=lambda i:rows[i]["features"][0])[:k],
                   batch=sorted(ids,key=lambda i:-ev[i])[:k],
                   sequential=causal_allocation(ev,np.quantile(cc,2/3),k),
                   downstream=causal_allocation(future,np.quantile(cc+.25*downstream.predict(xc),2/3),k))
    return dict(train=len(tr),calibrate=len(cal),test=len(rows),calibration=calibration,
                retrieval={a:{m:float(np.mean([r["arms"][a][m] for r in rows]))
                              for m in row} for a,row in rows[0]["arms"].items()},
                intervals={a:interval([r["arms"]["fusion"]["recall3"]-r["arms"][a]["recall3"]
                                       for r in rows]) for a in ("whole","history","recent") if a in rows[0]["arms"]},
                policies={a:summarize(rows,sel) for a,sel in schedules.items()},
                downstream_minus_random=interval([reward(r)*(int(i in schedules["downstream"])-int(i in schedules["random"]))
                                                  for i,r in enumerate(rows)]),
                schedules=schedules,ev=ev.tolist())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("train","test","out"):p.add_argument(arg,type=Path)
    a=p.parse_args()
    r=evaluate(json.loads(a.train.read_text())["rows"],json.loads(a.test.read_text())["rows"])
    with a.out.open("x",encoding="utf-8") as f:json.dump(r,f,indent=2)
    print(json.dumps({k:v for k,v in r.items() if k not in ("schedules","ev")},indent=2))
