"""Score historical pytest shortlists again using additional parent-source evidence."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

from scripts.change_issue_titles import REV, public_issue
from scripts.change_localization import features, git, history, metrics, rank, terms
from scripts.source_interventions import FIT, rr, source_orders


def probe(repo):
    cases=json.loads((FIT.parent/"issues.json").read_text())["rows"]
    cases={r["sha"]:r for r in cases}
    weights=json.loads(FIT.read_text())["weights"]["learned"]
    events,paths=history(repo,REV,"_pytest")
    posts,counts,last=defaultdict(Counter),Counter(),{}
    rows=[]
    for step,(sha,subject,changes) in enumerate(events):
        if sha in cases:
            old=cases[sha]
            q=public_issue(old["issue"])["title"]
            if hashlib.sha256(q.encode()).hexdigest()!=old["title_sha256"]:
                raise ValueError("Issue title changed")
            tree=git(repo,"ls-tree","-r",sha+"^1","--","src/_pytest")
            objects={p:m.split()[2] for line in tree.splitlines() for m,p in [line.split("\t",1)] if p in paths}
            assert set(objects)==paths
            files=sorted(paths)
            x,_=features(files,posts,last,counts,step,q)
            hist=rank(dict(zip(files,np.array(x)@weights)))
            whole,chunk,_=source_orders(repo,objects,q)
            gold=paths.intersection(changes)
            assert bool(set(hist[:6])&gold)==old["reachable"]
            orders=dict(history=hist,whole=whole,chunk=chunk,
                        fusion=rank(rr([hist,whole,chunk])),no_history=rank(rr([whole,chunk])),
                        no_chunk=rank(rr([hist,whole])),no_whole=rank(rr([hist,chunk])))
            rows.append(dict(sha=sha,issue=old["issue"],arms={n:dict(**metrics(o,gold),
                             hit6=int(bool(set(o[:6])&gold))) for n,o in orders.items()}))
        for p,op in changes.items():
            if op=="D":
                paths.discard(p)
                posts.pop(p,None)
                counts.pop(p,None)
                last.pop(p,None)
            else:
                paths.add(p)
                posts[p].update(terms(subject))
                counts[p]+=1
                last[p]=step
    return rows


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("repo",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    rows=probe(a.repo)
    with a.out.open("x",encoding="utf-8") as f:json.dump(rows,f,indent=2)
    for n in rows[0]["arms"]:
        print(n,sum(r["arms"][n]["hit6"] for r in rows),
              "rescued",sum(r["arms"][n]["hit6"] and not r["arms"]["history"]["hit6"] for r in rows))
