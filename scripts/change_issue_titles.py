"""Locked transport test using public issue titles and Git-derived change labels."""
import argparse
from collections import Counter, defaultdict, deque
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np

from scripts.change_localization import features, git, history, local_choice, metrics, rank, terms

REV = "b55ab2aabb68c0ce94c3903139b062d0c2790152"
ISSUE = re.compile(r"\b(?:fix(?:es|ed)?|clos(?:e|es|ed)|resolv(?:e|es|ed))\s+#(\d+)\b", re.I)


def linked_issue(repo, sha):
    body = git(repo,"show","-s","--format=%B",sha)
    match = ISSUE.search(body)
    parents = git(repo,"show","-s","--format=%P",sha).split()
    if not match and len(parents) == 2:
        messages = git(repo,"log","--no-merges","--format=%B",parents[0]+".."+parents[1])
        match = ISSUE.search(messages)
    return int(match[1]) if match else None


def public_issue(number):
    # Filter upstream output. No local storage of issue bodies, comments or user identities.
    proc = subprocess.run(["gh","api",f"repos/pytest-dev/pytest/issues/{number}",
                           "--jq","{title,created_at,is_pr:has(\"pull_request\")}"],
                          capture_output=True,timeout=30)
    if proc.returncode:
        return None
    return json.loads(proc.stdout)


def evaluate(repo, ranker, utility):
    events, paths = history(repo,REV,"_pytest")
    postings, counts, last = defaultdict(Counter), Counter(), {}
    excerpts = defaultdict(lambda:deque(maxlen=2))
    fit = utility["fit"]
    seen, rows, coverage = set(), [], Counter()
    for step,(sha,subject,changes) in enumerate(events):
        gold = paths.intersection(changes)
        if step >= 400 and gold:
            coverage["eligible"] += 1
            issue = linked_issue(repo,sha)
            if issue and coverage["candidates"] < 40:
                coverage["candidates"] += 1
                if issue in seen:
                    coverage["repeat"] += 1
                else:
                    seen.add(issue)
                    info = public_issue(issue)
                    if info is None:
                        coverage["api_failure"] += 1
                    elif info["is_pr"]:
                        coverage["pull_request"] += 1
                    elif datetime.fromisoformat(info["created_at"]).timestamp() > int(git(repo,"show","-s","--format=%ct",sha)):
                        coverage["future"] += 1
                    else:
                        q = info["title"]
                        files = sorted(paths)
                        x, orders = features(files,postings,last,counts,step,q)
                        scores = dict(zip(files,np.array(x) @ ranker["weights"]["learned"]))
                        orders["learned"] = rank(scores)
                        orders["fusion3"] = rank({p:sum(1/(61+orders[n].index(p))
                                                    for n in ("bm25","recent","frequency")) for p in files})
                        c = orders["learned"][:6]
                        variables = np.array([scores[c[0]]-scores[c[1]],orders["fusion3"].index(c[0])])
                        pred = float(((variables-fit["mean"])/fit["scale"]) @ fit["coef"] + fit["intercept"])
                        options = [p+" | "+" / ".join(excerpts[p]) for p in c]
                        call = local_choice(q,options)
                        choice = call.pop("selected")
                        chosen = c[options.index(choice)] if choice else None
                        rows.append(dict(sha=sha, issue=issue,title_sha256=hashlib.sha256(q.encode()).hexdigest(),
                                         scores={n:metrics(o,gold) for n,o in orders.items()},
                                         benefit_estimate=pred, spend=pred>0, base=int(c[0] in gold),
                                         second=int(chosen in gold), reachable=bool(gold.intersection(c)),
                                         selected=chosen, default_path=c[0], **call))
        for p,action in changes.items():
            if action == "D":
                paths.discard(p)
                counts.pop(p,None)
                last.pop(p,None)
                postings.pop(p,None)
                excerpts.pop(p,None)
            else:
                paths.add(p)
                counts[p] += 1
                last[p] = step
                tokens = terms(subject)
                postings[p].update(tokens)
                excerpts[p].append(" ".join(tokens[:24]))
    return dict(head=REV,coverage=coverage,rows=rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repo","ranker","utility","out"):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    if a.out.exists():
        p.error("Choose a new output path")
    result = evaluate(a.repo,json.loads(a.ranker.read_text()),json.loads(a.utility.read_text()))
    with a.out.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(result["coverage"],len(result["rows"]))
