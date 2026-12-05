"""Summarize locked matched-call schedules and task groups; no provider calls."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

from scripts.memora_seven import ARMS, PERSONAS, rubric, selectors
from trace_mem.memora_benchmark import questions


def summarize(repo, private, results, policies):
    tasks=defaultdict(lambda:defaultdict(list))
    for name in PERSONAS:
        path=rubric(repo/"data/weekly"/name)
        prompts=questions(path,selectors(path))
        predictions=json.loads((private/(name+".json")).read_bytes())["rows"]
        assert [q.identifier for q in prompts]==[r["key"] for r in predictions]
        for a in ARMS:
            scores=results["personas"][name]["arms"][a]["scores"]
            for q,s in zip(prompts,scores,strict=True):tasks[q.task][a].append(s)
    lines=["# Supplemental analyses","","## Descriptive task breakdown","",
           "| Task | Questions | V5 mean FAMA | First-passage mean FAMA |","|---|---:|---:|---:|"]
    for name,arms in sorted(tasks.items()):
        lines.append(f"| {name} | {len(arms['v5'])} | {mean(arms['v5']):.4f} | {mean(arms['bm25_first']):.4f} |")
    lines.extend(["","## Frozen intervention schedules","",
                  "| Plan | Total V5 opportunities used | Mean FAMA | Improved questions | Harmed questions |",
                  "|---|---:|---:|---:|---:|"])
    for rule in ("zero","earliest","random","margin","learned","all"):
        rows=[v[rule] for v in policies["personas"].values()]
        lines.append(f"| {rule} | {sum(v['calls'] for v in rows)} | {mean(v['fama'] for v in rows):.4f} | "
                     f"{sum(v['gains'] for v in rows)} | {sum(v['harms'] for v in rows)} |")
    lines.extend(["","Each intermediate policy had five opportunities on each of seven personas. Each selected question uses its locked V5 outcome. Gains and harms compare per-question FAMA against its first-passage answer. No calls were repeated for this replay. The random arm is a single seeded draw. Held-out Memora scoring labels and predictions were excluded from scheduling. The policy learned file-localization utility on Click; moving to fractional FAMA on conversation answers changes the prediction target.","","[Schedule protocol](selection-protocol.md) · [Frozen schedules](schedules.json) · [Policy results](selection-results.json)"])
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("repo","private","results","policies","report"):p.add_argument(k,type=Path)
    a=p.parse_args()
    text=summarize(a.repo,a.private,json.loads(a.results.read_bytes()),json.loads(a.policies.read_bytes()))
    with a.report.open("x",encoding="utf-8") as f:f.write(text)
