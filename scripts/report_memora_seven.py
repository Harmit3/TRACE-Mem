"""Verify the private prediction locks and render a public seven-persona aggregate."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
from statistics import mean

import numpy as np

from scripts.memora_seven import ARMS, PERSONAS, digest


def report(result, private):
    studies=result["personas"]
    if set(studies)!=set(PERSONAS):raise ValueError("Incomplete persona coverage")
    locks=json.loads((private/"lock.json").read_bytes())
    if locks!=result["prediction_hashes"]:raise ValueError("Wrong prediction lock")
    totals=Counter()
    differences=[]
    table=[]
    for p in PERSONAS:
        artifact=private/(p+".json")
        if digest(artifact)!=locks[p]:raise ValueError("Prediction mismatch")
        pred=json.loads(artifact.read_bytes())
        s=studies[p]
        arms=s["arms"]
        if set(arms)!=set(ARMS):raise ValueError("Missing arm")
        for a in ARMS:
            v=arms[a]
            if len(v["scores"])!=len(pred["rows"]) or v["n"]!=len(v["scores"]):
                raise ValueError("Wrong denominator")
            assert abs(mean(v["scores"])-v["fama"])<1e-12 and all(0<=x<=1 for x in v["scores"])
            for k in ("memory_presence","forgetting_absence"):
                assert 0<=v.get(k+"_correct",0)<=v.get(k+"_total",0)
            for k,val in v.items():
                if isinstance(val,int):totals[(a,k)]+=val
        a,b=(arms[k]["fama"] for k in ARMS)
        differences.append(a-b)
        table.append(f"| {p.replace('_',' ')} | {s['sessions']} | {arms['v5']['n']} | {a:.3f} | {b:.3f} | {a-b:+.3f} |")
    for a in ARMS:assert abs(mean(studies[p]["arms"][a]["fama"] for p in PERSONAS)-result["macro"][a])<1e-12
    # Exhaustive nonparametric bootstrap of the seven paired persona means.
    indices=np.array(list(product(range(7),repeat=7)),dtype=np.uint8)
    ci=np.quantile(np.asarray(differences)[indices].mean(axis=1),[.025,.975])
    lines=["# Weekly Memora reader transfer", "",
           f"Across seven previously untested weekly personas the experimental V5 transcript reader scored **{result['macro']['v5']:.4f}** mean local-judge FAMA. The first BM25 passage alone scored **{result['macro']['bm25_first']:.4f}**. A score of 1 is best.",
           "", "| Persona | Sessions | Questions | V5 | BM25 first | Difference |","|---|---:|---:|---:|---:|---:|",*table,
           "",f"The average paired difference was {mean(differences):+.4f}. A descriptive paired persona-bootstrap 95% interval was [{ci[0]:+.4f}, {ci[1]:+.4f}], resampling seven persona means with replacement. These seven personas exhaust the eligible weekly directories. The interval does not establish generalization to new users.",
           "", "| Method | Presence checks passed | Forgetting-absence checks passed | Abstained | Reader errors | Judge errors |",
           "|---|---:|---:|---:|---:|"]
    for a in ARMS:
        lines.append(f"| {a} | {totals[a,'memory_presence_correct']}/{totals[a,'memory_presence_total']} | {totals[a,'forgetting_absence_correct']}/{totals[a,'forgetting_absence_total']} | {totals[a,'abstained']} | {totals[a,'reader_failures']} | {totals[a,'judge_failures']} |")
    lines.extend(["","FAMA uses the pinned upstream arithmetic per question, then averages questions within persona. Check counts pool individual rubric checks among successfully scored questions. Any reader or judge failure earns zero in the primary mean. Absence credit tests what an answer says; it cannot verify storage deletion.",
                  "", "| Local Qwen use | Physical calls | Input tokens | Output tokens | Cumulative provider seconds |",
                  "|---|---:|---:|---:|---:|"])
    for k in ("reader","judge"):
        d=result[k]
        lines.append(f"| {k} | {d['attempts']} | {d['input_tokens']} | {d['output_tokens']} | {d['latency_ms']/1000:.1f} |")
    lines.extend(["","## Interpretation and reproducibility","",
                  "One weekly history was isolated per persona. Only user utterances observed by the query cutoff entered BM25. V5 selected exact excerpts from up to eight passages within a 3,000-byte envelope. The baseline returns the first retained passage verbatim. The reader and adapted answer-only rubric judge used the same pinned local Qwen checkpoint. There was no independent human adjudication. A first-passage baseline is a narrow comparator. The controlled reader comparison does not measure managed memory acquisition, authorization, physical forgetting, monthly or quarterly recall.",
                  "", "The two sealed personas and the previously studied content writer were excluded. Only the public research transcript condition was exercised. No application profiles were used or modified. Predictions were locked across all seven before scoring; lookup inputs exclude annotations and scorer labels. Raw texts, judgments and model caches remain outside Git.",
                  "", "Run from the checkout with the pinned public Memora checkout and a fresh ignored results directory. The protocol and results record the dataset and model pins. CPython 3.14, Ollama, seed 23, 4,096-token model context. This was an AI-assisted engineering evaluation.",
                  "", "~~~text","python -m scripts.memora_seven MEMORA_REPO results/new-seven-run new-aggregate.json",
                  "python -m scripts.report_memora_seven new-aggregate.json results/new-seven-run new-report.md","~~~",
                  "", "[Frozen protocol](protocol.md) · [Aggregate data and usage](results.json)"])
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for k in ("results","private","output"):parser.add_argument(k,type=Path)
    a=parser.parse_args()
    text=report(json.loads(a.results.read_bytes()),a.private)
    with a.output.open("x",encoding="utf-8") as f:f.write(text)
