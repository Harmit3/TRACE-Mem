"""Fixed normalized exact-match scoring, after all predictions are present."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from scripts.extension_fixtures import put

def normalize(text):
    # Ignore currency/group separators, terminal punctuation, case and surrounding whitespace.
    return re.sub(r"(?<=\d),(?=\d)","",text.casefold().strip().strip(" .!?").replace("$","")).strip()

def main():
    root=Path("results/extension-v1")
    files=sorted((root/"predictions").glob("*.json"))
    if len(files)!=82:
        raise ValueError("Expected 42 owner and 40 generated predictions")
    hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}
    lock=root/"predictions-lock.json"
    if lock.exists() and json.loads(lock.read_bytes())!=hashes:
        raise ValueError("Locked predictions changed")
    put(lock,hashes)
    groups=defaultdict(Counter)
    details=[]
    private=[]
    for f in files:
        row=json.loads(f.read_bytes())
        keys=json.loads((root/"fixtures/keys"/(row["case"]+".json")).read_bytes())
        match=row["stop"]=="stop" and normalize(row["answer"]) in {normalize(k) for k in keys[row["question"]-1]}
        group=("owner" if row["case"]=="owner" else "generated")+"/"+row["model"]+"/"+("enabled" if row["enabled"] else "disabled")
        groups[group].update(n=1,correct=int(match),incomplete=int(row["stop"]!="stop"),ms=row["ms"],
                             input=row["input"] or 0,output=row["output"] or 0)
        details.append({k:row[k] for k in ("case","model","question","enabled","client","stop","ms","input","output")}|dict(
            correct=match,returned_sources=len(row["evidence"])))
        fixture=json.loads((root/"fixtures"/(row["case"]+".json")).read_bytes())
        private.append(row|dict(correct=match,question_text=fixture["questions"][row["question"]-1],expected=keys[row["question"]-1]))
    put(root/"private-trial-report.json",private)
    put(Path("docs/extension/pilot.json"),dict(groups=groups,questions=details,lock=sha256(lock.read_bytes()).hexdigest()))
    for group,data in sorted(groups.items()):
        print(group,dict(data))

if __name__=="__main__":
    main()
