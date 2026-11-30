"""Retrospective nominations and adapted FAMA. Emit only number-indexed public aggregates."""
from collections import Counter
import csv
import json
from pathlib import Path

from scripts.components_universal_v5 import OUT
from scripts.run_memora import write
from scripts.run_memora_failure_isolation import DESIGN
from scripts.summarize_authorized_evidence import metrics, score


def load(path):
    return json.loads(path.read_bytes())


def main():
    root = OUT/"blind"
    arms = load(root/"arms.json")
    predictions = {a:load(root/a/"predictions.json") for a in arms}
    if not all(len(rows)==15 for rows in predictions.values()):
        raise ValueError("Incomplete blind predictions")
    references = load(DESIGN)["questions"]
    previous = Path("results/universal-v4")
    grouped = {"step29":load(Path("results/memora-step29/scored.json"))["rows"]}
    grouped.update({"v4-"+a:load(previous/a/"scoring/scored.json")["rows"] for a in ("source","dual")})
    stages, usage, matched = {}, {}, []
    for arm in arms:
        folder = root/arm
        counts = Counter()
        for row,trace,ref in zip(predictions[arm],load(folder/"trace.json"),references,strict=True):
            targets = set(ref["spans"])
            found = {key:len(targets.intersection(values)) for key,values in trace.items()}
            counts.update(found)
            matched.append({"arm":arm,"number":row["number"],"nominated":len(targets),**found})
            row.update(nominated_source_turns=len(targets),retrieved_turns=found["retrieved"])
        stages[arm] = dict(counts)
        if arm=="step29-retrieval":
            if [r["retrieved_turns"] for r in predictions[arm]] != [r["retrieved_turns"] for r in grouped["step29"]]:
                raise ValueError("Archived Step 29 post-trim coverage did not reproduce")
            continue
        dest = folder/"scoring"
        dest.mkdir(exist_ok=False)
        write(dest/"predictions.json",predictions[arm])
        write(dest/"safety.json",load(folder/"safety.json"))
        result = score(Path("third_party/Memora"),dest)
        grouped[arm] = result["rows"]
        modes = load(folder/"usage.json").values()
        samples = load(folder/"resources.json")
        usage[arm] = {"reader":{k:sum(v[k] for v in modes) for k in ("attempts","cache_hits","input_tokens","output_tokens","latency_ms")},
                      "judge":result["provider"],"reader_wall_seconds":samples["wall_seconds"],
                      "sample_max_mib":{k:max((r[k] for r in samples["samples"] if r[k] is not None),default=None)
                                        for k in samples["samples"][0]}}
        print(arm,"scored",flush=True)
    common = set.intersection(*[{r["number"] for r in rows if r["metrics"] is not None} for rows in grouped.values()])
    summary = {arm:metrics(rows,common) for arm,rows in grouped.items()}
    write(OUT/"report.json",{"arms":summary,"stages":stages,"common":sorted(common),"usage":usage})
    rows = [{"arm":arm,"number":r["number"],"delivered":r["retrieved_turns"],
             "outcome":r["missing_reason"] or ("abstention" if r["abstained"] else "answered"),
             "fama":r["metrics"]["fama_arithmetic"] if r["metrics"] is not None else ""}
            for arm,records in grouped.items() for r in records]
    for filename,records in (("questions.csv",rows),("stages.csv",matched)):
        with (OUT/filename).open("w",newline="",encoding="utf8") as out:
            writer=csv.DictWriter(out,fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)


if __name__=="__main__":
    main()
