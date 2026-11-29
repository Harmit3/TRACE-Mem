"""Open nominations and rubrics only after the three blind prediction sets exist."""
import json
from pathlib import Path

from scripts.evaluate_universal_v4 import ARMS, OUT, REPO
from scripts.run_memora import write
from scripts.run_memora_failure_isolation import DESIGN
from scripts.summarize_authorized_evidence import COMPARATOR, metrics, score
from scripts.run_memora import sha


def main():
    predictions = {arm: json.loads((OUT / arm / "predictions.json").read_bytes()) for arm in ARMS}
    nominations = json.loads(DESIGN.read_bytes())["questions"]
    archived = Path("results/memora-step26/scored.json")
    if sha(archived) != COMPARATOR:
        raise ValueError("Archived scorer output hash mismatch")
    rows = json.loads(archived.read_bytes())["rows"]
    summary = {arm: metrics([r for r in rows if r["reader"] == "v2" and r["mode"] == arm], set())
               for arm in ("structured-b2", "transcript-diagnostic")}
    for arm in ARMS:
        out = OUT / arm
        traces = json.loads((out / "trace.json").read_bytes())
        totals = dict(acquired=0, active=0, retrieved=0)
        for row, trace, nomination in zip(predictions[arm], traces, nominations, strict=True):
            spans = set(nomination["spans"])
            counts = {stage: len(spans.intersection(values)) for stage, values in trace.items()}
            for stage in counts:
                totals[stage] += counts[stage]
            row.update(nominated_source_turns=len(spans), retrieved_turns=counts["retrieved"])
        scoring = out / "scoring"
        scoring.mkdir(exist_ok=False)
        write(scoring / "safety.json", json.loads((out / "safety.json").read_bytes()))
        write(scoring / "predictions.json", predictions[arm])
        report = score(REPO, scoring)
        summary[arm] = metrics(report["rows"], set()) | {"coverage": totals}
        write(OUT / "aggregate.json", summary)
        print(arm, summary[arm]["failure_inclusive_macro_fama"], flush=True)


if __name__ == "__main__":
    main()
