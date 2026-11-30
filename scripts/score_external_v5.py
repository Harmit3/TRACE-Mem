"""Open only the development references after all blind predictions for a dataset exist."""
import ast
from collections import Counter
from hashlib import sha1
import json
import mmap
from pathlib import Path
import re
import string
import sys
import unicodedata

from scripts.external_v5 import ROOT,ARCH,INDICES,MODES,load
from scripts.components_universal_v5 import OUT
from scripts.longmemeval_inputs import DESIGN
from scripts.longmemeval_score import evidence_labels,official_prompt,judge_prediction,recall
from scripts.compare_local_verifiers import QWEN,SETTINGS
from scripts.run_memora import sha,write
from trace_mem.providers import ChatProvider,ProviderConfig


def selected_records(path,ids):
    """Read only selected top-level records from the pinned pretty-printed release."""
    with path.open("rb") as inp, mmap.mmap(inp.fileno(),0,access=mmap.ACCESS_READ) as raw:
        marker=b'\n    {\n        "question_id"'
        for key in ids:
            pat=marker+b': '+json.dumps(key).encode()
            pos=raw.find(pat)
            if pos<0:
                raise ValueError("Selected question missing")
            end=raw.find(b'\n    }',pos+len(pat))
            if end<0:
                raise ValueError("Invalid dataset boundary")
            record=json.loads(raw[pos:end+6])
            if record["question_id"]!=key:
                raise ValueError("Invalid record selection")
            yield record


def official_locomo():
    import numpy as np
    import regex
    sys.path.append(str(OUT/"scoring-deps"))
    from nltk.stem import PorterStemmer
    code=(OUT/"locomo/evaluation.py").read_bytes()
    if sha1(b"blob "+str(len(code)).encode()+b"\0"+code).hexdigest()!="8f597dd687e66832da1f6f04a169e05622049576":
        raise ValueError("Unexpected LoCoMo metric")
    names={"normalize_answer","_normalize","f1","f1_score","eval_question_answering"}
    functions=[n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name in names]
    ns=dict(ps=PorterStemmer(),np=np,regex=regex,Counter=Counter,string=string,unicodedata=unicodedata)
    exec(compile(ast.Module(body=functions,type_ignores=[]),"pinned-locomo-qa","exec"),ns)
    return ns["eval_question_answering"]


def score(name):
    folder=ROOT/name
    rows=load(folder/"predictions.json")
    if len(rows)!=(20 if name=="locomo" else 84):
        raise ValueError("Incomplete blind run")
    if name=="locomo":
        sample=min(load(OUT/"locomo/data.json"),key=lambda x:x["sample_id"])
        metric=official_locomo()
    else:
        cfg=load(DESIGN)
        data=Path("data/longmemeval/s.json")
        if sha(data)!=cfg["dataset_sha256"]:
            raise ValueError("Unexpected LongMemEval source")
        refs=dict(zip([r["case"] for r in load(ARCH/"inputs.json")],selected_records(data,cfg["selected"]),strict=True))
        prompt=official_prompt(Path("third_party/LongMemEval"),cfg)
        judge=ChatProvider(ProviderConfig("ollama",QWEN,84,**(SETTINGS|{"max_output_tokens":16})),folder/"v5judge.sqlite")
    groups={}
    public=[]
    for row in rows:
        key=row["case"]
        g=groups.setdefault(row["mode"],Counter())
        g.update(questions=1,seconds=row["seconds"],input_tokens=row["input_tokens"],output_tokens=row["output_tokens"],
                 source_bytes=row["source_bytes"])
        g[row["status"]]+=1
        if name=="locomo":
            qa=dict(sample["qa"][key])
            qa.setdefault("answer","")
            qa["prediction"]=row["text"] or "No information available."
            scores,_,_=metric([qa])
            value=float(scores[0]) if row["status"]!="invalid" else 0.
            targets=set(qa.get("evidence",[]))
            hits=len(targets.intersection(row["retrieved"]))
            den=len(targets)
        else:
            ref=refs[key]
            missing=row["status"] in ("incomplete","quarantined")
            verdict=row["status"] if missing else judge_prediction(judge,prompt,ref,row)
            value=float(verdict=="correct")
            if verdict=="invalid-judge":
                g["invalid_judge"]+=1
            sessions,turns=evidence_labels(ref)
            _,pair=recall(row["retrieved"],sessions,turns,"_abs" in ref["question_id"])
            hits,den=pair or (0,0)
        g.update(points=value,evidence_hits=hits,evidence_total=den)
        public.append({"case":key,"mode":row["mode"],"status":row["status"],"score":value})
    for g in groups.values():
        g["score"]=g["points"]/g["questions"]
    write(OUT/(name+"-summary.json"),{"modes":groups,"rows":public,"blind_sha256":sha(folder/"predictions.json"),
          "prediction_bytes":(folder/"predictions.json").stat().st_size,"usage":load(folder/"usage.json"),
          "judge":judge.stats() if name!="locomo" else None})


if __name__=="__main__":
    score(sys.argv[1])
