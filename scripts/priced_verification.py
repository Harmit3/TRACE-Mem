"""Prospectively specified policy for optionally purchasing a second local prediction."""
import argparse
import json
from pathlib import Path
import random

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from scripts.change_utility import causal_allocation
from scripts.source_interventions import collect, REPOS
from scripts.source_utility import head, reward, summarize

PINS = {"rich": "43d3b04725ab9731727fb1126e35980c62f32377",
        "sphinx": "847ad0c991e21db9daa02fec09acbd456f353300"}
PRICE = 0.0002


def tokens(row):
    return row["input"] + row["output"]


def schedule(dev, observed_features):
    train, cal = dev[:48], dev[48:72]
    scale = StandardScaler().fit([r["features"] for r in train])
    x, xc = [scale.transform([r["features"] for r in part]) for part in (train, cal)]
    xt = scale.transform(observed_features)
    predictions = []
    for sign in (1,-1):
        y, yc = [np.array([int(reward(r)==sign) for r in part]) for part in (train,cal)]
        predictions.append(head(x,y,xc,yc,xt))
    def signed(index):
        g,h = (p[index] for p in predictions)
        return (g-h)/np.maximum(1,g+h)
    cost = Ridge(alpha=10).fit(x,[tokens(r) for r in train])
    correction = np.mean([tokens(r) for r in cal]-cost.predict(xc))
    tc,tt = [np.maximum(1,cost.predict(v)+correction) for v in (xc,xt)]
    value = signed(2)-PRICE*tt
    n=len(xt)
    k=n//3
    ids=list(range(n))
    margin=[f[0] for f in observed_features]
    cut=np.quantile([r["features"][0] for r in cal],1/3)
    def optional(scores):
        return [i for i in ids if scores[i]>0][:k]
    schedules=dict(zero=[],all=ids,earliest=ids[:k],random=random.Random(73).sample(ids,k),
                   low_margin_exact=sorted(ids,key=margin.__getitem__)[:k],
                   low_margin_optional=[i for i in ids if margin[i]<=cut][:k],
                   exact_online=causal_allocation(value,np.quantile(signed(0)-PRICE*tc,2/3),k),
                   unpriced=optional(signed(2)),uncalibrated=optional(signed(1)-PRICE*tt),
                   priced=optional(value))
    return schedules, tt, predictions


def evaluate(rows, dev):
    schedules, tt, predictions = schedule(dev,[r["features"] for r in rows])
    base=sum(r["base"] in r["gold"] for r in rows)
    net=[reward(r)-PRICE*tokens(r) for r in rows]
    policies={}
    for name, ids in schedules.items():
        stats=summarize(rows,ids)
        used=stats["input"]+stats["output"]
        policies[name]=dict(**stats,tokens=used,net_vs_zero=stats["correct"]-base-PRICE*used,
                            expected_uniform_net=float(len(ids)*np.mean(net)))
    brier={}
    for label,sign,(_,raw,prob) in zip(("gain","harm"),(1,-1),predictions):
        observed=np.array([reward(r)==sign for r in rows],dtype=int)
        brier[label]=dict(raw=float(np.mean((raw-observed)**2)),
                          calibrated=float(np.mean((prob-observed)**2)),events=int(sum(observed)))
    return dict(policies=policies,schedules=schedules,brier=brier,
                invalid=sum(not r["valid"] for r in rows),
                token_mae=float(np.mean(abs(tt-[tokens(r) for r in rows]))))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("package",choices=PINS)
    p.add_argument("repo",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    if a.output.exists():p.error("Choose a fresh result file")
    REPOS[a.package]=PINS[a.package]
    data=collect(a.repo,a.package)
    dev=json.loads(Path("research/source_interventions/click.json").read_bytes())["rows"]
    data["evaluation"]=evaluate(data["rows"],dev)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)
        f.write("\n")
    print(a.package,len(data["rows"]),data["evaluation"]["policies"]["priced"])
