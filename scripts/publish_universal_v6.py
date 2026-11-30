"""Publish only aggregate statistics and anonymous question numbers."""
from pathlib import Path
import json
from scripts.run_memora import write, sha

ROOT=Path("results/universal-v6")
DEST=Path("research/universal_v6")


def load(p):
    return json.loads(p.read_bytes())


def main():
    lines=["# Universal V6 measured results","",
           "All means include every selected question. Invalid or unavailable predictions receive zero. The Memora score is locally judged macro FAMA. LoCoMo uses the pinned official QA metric. LongMemEval uses the official judging prompts adapted to local Qwen.",
           "", "Calls and token counts below are actual uncached reader work. Rows that share cached results can therefore have different observed costs under the same configured ceiling. Source coverage is aggregated across question–source pairs. Candidate coverage counts all eligible sources before ranking. ‘Errors’ includes unavailable managed histories and invalid judge or reader outputs."]
    reports={}
    for study in ("memora","calculation","locomo","longmemeval"):
        data=load(ROOT/study/"public.json")
        locked=load(ROOT/study/"lock.json")
        if any(sha(ROOT/study/name)!=digest for name,digest in locked.items()):
            raise ValueError("Prediction lock mismatch")
        data["prediction_lock_sha256"]=sha(ROOT/study/"lock.json")
        reports[study]=data
        lines+=["","## "+study,"","| Method | Mean | Eligible | Delivered | Abstentions | Errors | Calls | Tokens in / out | Provider seconds |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for name,r in data["arms"].items():
            lines.append(f"| {name} | {r['failure_inclusive']:.3f} | {r['eligible']}/{r['nominated']} | {r['delivered']}/{r['nominated']} | {r['abstentions']} | {r['errors']} | {r['attempts']} | {r['input_tokens']} / {r['output_tokens']} | {r['latency_ms']/1000:.1f} |")
        judge=data["judge"]
        lines+=["",f"Scoring used {judge['attempts']} local calls, {judge['input_tokens']} input and {judge['output_tokens']} output tokens. Reported provider cost was USD 0.",
                "","| Question | V5 score | V6 score | V6 outcome | Nominated sources delivered |",
                "|---:|---:|---:|---|---:|"]
        for r in data["questions"]:
            if r["arm"] in ("v6","subtotal"):
                v5=next((q["score"] for q in data["questions"] if q["number"]==r["number"] and q["arm"]=="v5"),None)
                baseline="—" if v5 is None else f"{v5:.3f}"
                lines.append(f"| {r['number']} | {baseline} | {r['score']:.3f} | {r['outcome']} | {r['delivered']} |")
    lines+=["","The JSON record contains every arm’s numbered outcomes, per-question word counts, provider usage, and the managed ingestion measurements."]
    (DEST/"measurements.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    reports["diagnostic_ingestion"]=load(ROOT/"diagnostic-ingestion.json")
    reports["model_pilot"]=load(ROOT/"models/summary.json")
    write(DEST/"results.json",reports)


if __name__=="__main__":
    main()
