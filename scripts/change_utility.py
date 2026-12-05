"""Learn expected local reread benefit on Click and replay a budget on Flask."""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from scripts.change_budget import collect, summarize
from scripts.change_transfer import FLASK


def covariates(rows):
    return [[r["margin"],r["disagreement"]] for r in rows]


def causal_allocation(scores, threshold, budget):
    if not 0 <= budget <= len(scores):
        raise ValueError("Budget must fit horizon")
    chosen = []
    for i, score in enumerate(scores):
        left = budget - len(chosen)
        if left and (score >= threshold or left == len(scores)-i):
            chosen.append(i)
    return chosen


def run(repo, fitted, pairs):
    training = covariates(pairs)
    scale = StandardScaler().fit(training)
    x = scale.transform(training)
    model = Ridge(alpha=10).fit(x,[r["second"]-r["base"] for r in pairs])
    threshold = float(np.quantile(model.predict(x),2/3))
    observed = collect(repo,fitted,FLASK,"flask")
    rows = observed["rows"]
    scores = model.predict(scale.transform(covariates(rows)))
    schedules = {"ridge_batch": sorted(range(len(rows)),key=lambda i:-scores[i])[:12],
                 "ridge_causal": causal_allocation(scores,threshold,12)}
    for name, ids in schedules.items():
        observed["policies"][name] = summarize(rows,ids)
    observed["fit"] = dict(coef=model.coef_.tolist(), intercept=float(model.intercept_),
                           mean=scale.mean_.tolist(),scale=scale.scale_.tolist(),threshold=threshold)
    observed["schedules"] = schedules
    return observed


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repo","ranker","training","out"):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Choose a new output path")
    result = run(a.repo,json.loads(a.ranker.read_text()),json.loads(a.training.read_text())["rows"])
    with a.out.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps(result["policies"]))
