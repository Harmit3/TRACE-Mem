"""Apply the locked Click ranker to a separate first-parent repository history."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import time

import numpy as np

from scripts.change_localization import HEAD, features, history, metrics, rank, terms

FLASK = "2c1b30d0503cfb064f1cb252e6614a06915a362a"


def evaluate(repo, package, fitted):
    head = FLASK if package == "flask" else HEAD
    events, paths = history(repo, head, package)
    weights = fitted["weights"]["learned"]
    bias = fitted["intercepts"]["learned"]
    postings, counts, last = defaultdict(Counter), Counter(), {}
    rows = []
    for step, (sha, subject, changes) in enumerate(events):
        if step >= 400:
            files = sorted(paths)
            start = time.perf_counter_ns()
            x, orders = features(files, postings, last, counts, step, subject)
            scores = np.array(x) @ weights + bias
            orders["learned"] = rank(dict(zip(files, scores)))
            orders["fusion3"] = rank({p:sum(1/(61+orders[n].index(p))
                                           for n in ("bm25","recent","frequency")) for p in files})
            duration = time.perf_counter_ns() - start
            gold = paths.intersection(changes)
            if gold:
                rows.append(dict(step=step, sha=sha, seconds=duration/1e9,
                                 scores={n:metrics(o,gold) for n,o in orders.items()}))
        for p, action in changes.items():
            if action == "D":
                paths.discard(p)
                postings.pop(p,None)
                last.pop(p,None)
                counts.pop(p,None)
            else:
                paths.add(p)
                counts[p] += 1
                postings[p].update(terms(subject))
                last[p] = step
    diffs = [r["scores"]["learned"]["recall3"]-r["scores"]["fusion3"]["recall3"] for r in rows]
    rng = random.Random(73)
    draws = []
    for _ in range(2000):
        sample = []
        while len(sample) < len(diffs):
            i = rng.randrange(len(diffs)-4)
            sample.extend(diffs[i:i+5])
        draws.append(np.mean(sample[:len(diffs)]))
    means = {n:{k:float(np.mean([r["scores"][n][k] for r in rows])) for k in m}
             for n,m in rows[0]["scores"].items()}
    return dict(head=head, eligible=len(rows), means=means, delta=float(np.mean(diffs)),
                interval=np.quantile(draws,[.025,.975]).tolist(), rows=rows,
                postings_bytes=len(json.dumps(postings,sort_keys=True).encode()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",choices=["click","flask"])
    parser.add_argument("repo",type=Path)
    parser.add_argument("fit",type=Path)
    parser.add_argument("out",type=Path)
    a = parser.parse_args()
    with a.out.open("x", encoding="utf-8") as f:
        result = evaluate(a.repo,a.package,json.loads(a.fit.read_text()))
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k != "rows"}))
