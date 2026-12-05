"""Budget-matched second opinions using previously observed public change summaries."""
import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path
import random

import numpy as np

from scripts.change_localization import HEAD, history, features, local_choice, rank, terms


def allocations(rows):
    ids = list(range(len(rows)))
    if len(ids) != 36:
        raise ValueError("Incomplete locked cohort")
    return {
        "no_calls": [],
        "every_call": ids,
        "earliest": ids[:12],
        "random": random.Random(73).sample(ids, 12),
        "disagreement": sorted(ids, key=lambda i: -rows[i]["disagreement"])[:12],
        "low_margin": sorted(ids, key=lambda i: rows[i]["margin"])[:12],
        "oracle": sorted(ids, key=lambda i: rows[i]["base"] - rows[i]["second"])[:12],
    }


def summarize(rows, selected):
    calls = [rows[i] for i in selected]
    return dict(calls=len(calls), correct=sum(r["base"] for r in rows)
                + sum(r["second"]-r["base"] for r in calls),
                gains=sum(r["second"] > r["base"] for r in calls),
                harms=sum(r["second"] < r["base"] for r in calls),
                input=sum(r.get("input",0) for r in calls),
                output=sum(r.get("output",0) for r in calls),
                unknown_token_counts=sum("input" not in r for r in calls),
                invalid=sum(r["selected"] is None for r in calls),
                seconds=sum(r["seconds"] for r in calls))


def collect(repo, fit, head=HEAD, package="click"):
    events, paths = history(repo, head, package)
    postings, last, counts = defaultdict(Counter), {}, Counter()
    excerpts = defaultdict(lambda: deque(maxlen=2))
    weights = fit["weights"]["learned"]
    rows = []
    eligible = 0
    for step,(sha,subject,changes) in enumerate(events):
        gold = paths.intersection(changes)
        if step >= 400 and gold:
            eligible += 1
            if eligible > 12:
                files = sorted(paths)
                x, orders = features(files,postings,last,counts,step,subject)
                scores = dict(zip(files, np.array(x) @ weights))
                candidates = rank(scores)[:6]
                base = candidates[0]
                fused = rank({p:sum(1/(61+orders[n].index(p))
                                    for n in ("bm25","recent","frequency")) for p in files})
                options = [p+" | "+ " / ".join(excerpts[p]) for p in candidates]
                call = local_choice(subject, options)
                chosen = call.pop("selected")
                picked = candidates[options.index(chosen)] if chosen is not None else None
                rows.append(dict(sha=sha, base=int(base in gold), second=int(picked in gold),
                                 margin=float(scores[base]-scores[candidates[1]]),
                                 disagreement=fused.index(base), selected=picked, default_path=base,
                                 reachable=bool(gold.intersection(candidates)), **call))
                if eligible == 48:
                    break
        for p,action in changes.items():
            if action == "D":
                paths.discard(p)
                last.pop(p,None)
                counts.pop(p,None)
                postings.pop(p,None)
                excerpts.pop(p,None)
            else:
                paths.add(p)
                counts[p] += 1
                last[p] = step
                tokens = terms(subject)
                postings[p].update(tokens)
                excerpts[p].append(" ".join(tokens[:24]))
    return {"rows":rows, "policies":{name:summarize(rows,ids)
                                      for name,ids in allocations(rows).items()}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    p.add_argument("fit",type=Path)
    p.add_argument("out",type=Path)
    args = p.parse_args()
    if args.out.exists():
        p.error("Choose a new output path")
    result = collect(args.repo,json.loads(args.fit.read_text()))
    with args.out.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps(result["policies"]))
