"""Frozen source/history retrieval with public pre-change blobs and local rereading."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from math import log1p
from pathlib import Path
import re
import subprocess
import time

import numpy as np

from scripts.change_localization import HEAD, features, git, local_choice, metrics, rank, terms

REPOS = {"click": HEAD, "requests": "b25c87d7cb8d6a18a37fa12442b5f883f9e41741"}
FIT = Path(__file__).resolve().parents[1]/"research/change_localization/results.json"


def tokenize(text):
    return terms(re.sub(r"([a-z])([A-Z])", r"\1 \2", text))


@lru_cache(maxsize=256)
def blob(repo, oid):
    raw = subprocess.check_output(["git","-C",repo,"cat-file","blob",oid])
    lines = raw.decode("utf-8", errors="replace").splitlines()
    chunks = [Counter(tokenize("\n".join(lines[i:i+40]))) for i in range(0,len(lines),40)]
    whole = Counter()
    for c in chunks:
        whole.update(c)
    return whole, chunks or [Counter()]


def bm25(docs, query):
    lengths = [d.total() for d in docs]
    avg = sum(lengths)/len(docs) or 1
    weights = {t:log1p((len(docs)-n+.5)/(n+.5))
               for t in sorted(set(query)) if (n:=sum(t in d for d in docs))}
    return [sum(w*2.2*d[t]/(d[t]+1.2*(.25+.75*length/avg))
                for t,w in weights.items()) for d,length in zip(docs,lengths)]


def rr(orders):
    scores = Counter()
    for order in orders:
        scores.update({p:1/(11+i) for i,p in enumerate(order)})
    return scores


def source_orders(repo, objects, q):
    files = sorted(objects)
    data = [blob(repo,objects[p]) for p in files]
    whole = [d+Counter(tokenize(Path(p).stem)) for p,(d,_) in zip(files,data)]
    chunks = [(p,c) for p,(_,group) in zip(files,data) for c in group]
    query = tokenize(q)
    scores = bm25([c for _,c in chunks],query)
    best = defaultdict(float)
    for (p,_),s in zip(chunks,scores):
        best[p] = max(best[p],s)
    matched = {p:" ".join(sorted(set(query).intersection(d))[:16]) for p,d in zip(files,whole)}
    return rank(dict(zip(files,bm25(whole,query)))),rank(best),matched


def collect(repo, pkg):
    pattern = re.compile(rf"(?:src/)?{pkg}/[^/]+\.py$")
    head = REPOS[pkg]
    raw = git(repo,"log","--first-parent","-360","--format=@@%H%x09%s",
              "--diff-merges=first-parent","--no-renames","--name-status",head)
    events = []
    for line in raw.splitlines():
        if line.startswith("@@"):
            sha, subject = line[2:].split("\t",1)
            events.append((sha,subject,{}))
        elif "\t" in line:
            op,path = line.split("\t",1)
            if pattern.fullmatch(path):
                events[-1][2][path] = op
    events.reverse()
    assert len(events)==360
    weights = json.loads(FIT.read_text())["weights"]["learned"]
    postings, counts, last = defaultdict(Counter),Counter(),{}
    rows = []
    for i,(sha,q,changes) in enumerate(events):
        if i>=120 and any(op!="A" for op in changes.values()):
            tree = git(repo,"ls-tree","-r",sha+"^1","--",pkg,"src/"+pkg)
            objects = {}
            for entry in tree.splitlines():
                meta,p = entry.split("\t",1)
                if pattern.fullmatch(p):
                    objects[p] = meta.split()[2]
            gold = set(objects).intersection(changes)
            if gold:
                start = time.perf_counter()
                files = sorted(objects)
                x,_ = features(files,postings,last,counts,i,q)
                hist = rank(dict(zip(files,np.asarray(x)@weights)))
                whole,chunk,matched = source_orders(repo,objects,q)
                arms = dict(history=hist,whole=whole,chunk=chunk)
                scores = rr([hist,whole,chunk])
                fused = rank(scores)
                base = fused[0]
                feat = [scores[base]-scores[fused[1]],float(base==whole[0]),float(base==chunk[0]),
                        float(base==hist[0]),log1p(len(tokenize(q)))]
                for name,orders in [("no_history",[whole,chunk]),("no_chunk",[hist,whole]),
                                    ("no_whole",[hist,chunk])]:
                    arms[name] = rank(rr(orders))
                arms["fusion"] = fused
                candidates = fused[:6]
                elapsed = time.perf_counter()-start
                options = [p+" | "+matched[p] for p in candidates]
                call = local_choice(q,options)
                selection = call.pop("selected")
                alternate = candidates[options.index(selection)] if selection else base
                rows.append(dict(sha=sha,query_hash=hashlib.sha256(q.encode()).hexdigest(),
                                 features=feat, gold=sorted(gold),base=base,alternate=alternate,
                                 valid=bool(selection),index_seconds=elapsed,**call,
                                 arms={n:dict(**metrics(o,gold),hit6=int(bool(set(o[:6])&gold)))
                                       for n,o in arms.items()}))
                if len(rows)==(72 if pkg=="click" else 48):
                    break
        for p,op in changes.items():
            if op=="D":
                postings.pop(p,None)
                last.pop(p,None)
                counts.pop(p,None)
            else:
                postings[p].update(terms(q))
                counts[p]+=1
                last[p]=i
    return dict(repo=pkg,head=head,rows=rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",choices=REPOS)
    parser.add_argument("repo",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    if a.output.exists():parser.error("Choose a fresh output file")
    data=collect(a.repo,a.package)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2)
    print(a.package,len(data["rows"]),"cases")
