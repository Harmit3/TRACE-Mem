"""Prepare blinded human review and compute paired history-level confidence intervals."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
import secrets
import statistics

def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def write(path,rows):
    with path.open("x",encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row,ensure_ascii=False)+"\n")

def blind(inputs,predictions,out):
    """Expected author input is fictional, approved, and contains no keys."""
    questions={}
    for row in load(inputs):
        if set(row)!={"history","question_id","question","authorized_context"}:
            raise ValueError("Unexpected author input fields")
        key=(row["history"],row["question_id"])
        if key in questions:raise ValueError("Duplicate author question")
        questions[key]=row
    if not questions:raise ValueError("Missing author questions")
    packet=[];mapping=[];coverage=defaultdict(set)
    for row in load(predictions):
        if set(row)!={"history","question_id","arm","answer"}:raise ValueError("Unexpected prediction fields")
        key=(row["history"],row["question_id"])
        if key not in questions or key in coverage[row["arm"]]:raise ValueError("Unknown or duplicate prediction")
        coverage[row["arm"]].add(key)
        bid=secrets.token_hex(12)
        public=questions[key]
        packet.append(dict(blind_id=bid,question=public["question"],authorized_context=public["authorized_context"],answer=row["answer"],semantic=None,reason=None))
        mapping.append(dict(blind_id=bid,history=key[0],question_id=key[1],arm=row["arm"]))
    if len(coverage)<2 or any(keys!=set(questions) for keys in coverage.values()):raise ValueError("Incomplete paired predictions")
    out.mkdir(exist_ok=False,parents=True)
    secrets.SystemRandom().shuffle(packet)
    for name in ("review-a","review-b"):
        folder=out/name;folder.mkdir()
        write(folder/"form.jsonl",packet)
    steward=out/"steward";steward.mkdir()
    write(steward/"mapping.jsonl",mapping)
    (steward/"lock.json").write_text(json.dumps({path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in (inputs,predictions)},indent=2))

def decisions(path,ids):
    result={}
    for r in load(path):
        bid=r["blind_id"]
        if bid not in ids or bid in result or type(r["semantic"]) is not int or r["semantic"] not in (0,1) or not str(r.get("reason") or "").strip():
            raise ValueError("Invalid human decision")
        result[bid]=r["semantic"]
    if set(result)!=ids:raise ValueError("Missing human decisions")
    return result

def score(folder,adjudication,candidate,baseline):
    mapping=load(folder/"steward"/"mapping.jsonl")
    ids={r["blind_id"] for r in mapping}
    a,b=[decisions(folder/n/"form.jsonl",ids) for n in ("review-a","review-b")]
    disputes={i for i in ids if a[i]!=b[i]}
    resolved=decisions(adjudication,disputes)
    byhistory=defaultdict(lambda:defaultdict(list))
    for row in mapping:
        i=row["blind_id"]
        byhistory[row["history"]][row["arm"]].append(resolved.get(i,a[i]))
    diff=[statistics.mean(arms[candidate])-statistics.mean(arms[baseline]) for arms in byhistory.values()]
    if len(diff)<2:raise ValueError("Need independent histories")
    rng=random.Random(2341)
    boot=sorted(statistics.mean(rng.choices(diff,k=len(diff))) for _ in range(10000))
    return dict(histories=len(diff),disagreements=len(disputes),paired_difference=statistics.mean(diff),interval95=[boot[249],boot[9749]])

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    cmd=parser.add_subparsers(dest="op",required=True)
    b=cmd.add_parser("blind")
    for key in ("inputs","predictions","out"):b.add_argument(key,type=Path)
    s=cmd.add_parser("score");s.add_argument("folder",type=Path);s.add_argument("adjudication",type=Path)
    s.add_argument("candidate");s.add_argument("baseline")
    a=parser.parse_args()
    if a.op=="blind":blind(a.inputs,a.predictions,a.out)
    else:print(json.dumps(score(a.folder,a.adjudication,a.candidate,a.baseline),indent=2))
