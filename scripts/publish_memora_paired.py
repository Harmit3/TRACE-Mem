"""After scoring, join session nominations to locked packet IDs and export only counts."""
import argparse
import json
from pathlib import Path

from scripts.memora_paired import ARMS, PERSONA, ROOT, TASKS, digest, read_inputs, rubric, save


def nominated_sessions(value):
    found = set()
    if isinstance(value, list):
        for child in value:
            found.update(nominated_sessions(child))
    elif isinstance(value, dict):
        for key, child in value.items():
            if key == "session_id":
                if type(child) is not int:
                    raise ValueError("Unsupported nomination identifier")
                found.add(child)
            else:
                found.update(nominated_sessions(child))
    return found


def publish(repo, folder, target):
    history = read_inputs(repo.resolve())
    if folder.resolve().parent != ROOT/"results":
        raise ValueError("Expected a private run directory")
    results = json.loads((folder/"aggregate.json").read_bytes())
    lock = json.loads((folder/"lock.json").read_bytes())
    pred = folder/"predictions.json"
    if (lock != results["prediction_lock"] or lock["sha256"] != digest(pred)
            or results["phase"] != lock["phase"] or results["persona"] != PERSONA):
        raise ValueError("Mismatched private runs")
    groups = json.loads(rubric(history).read_bytes())["questions"]
    rows = json.loads(pred.read_bytes())["rows"]
    if len(rows) != len(ARMS)*len(TASKS):
        raise ValueError("Incomplete run")
    for metric, row in zip(results["rows"], rows, strict=True):
        question = groups[metric["task"]][lock["phase"]]
        if (row["arm"],row["task"],row["key"]) != (metric["arm"],metric["task"],question["question_id"]):
            raise ValueError("Unpaired metric")
        nominated = nominated_sessions(question["memory_evidence"])
        retrieved = {int(ref.split("/")[0]) for ref in row["refs"]}
        metric.update(nominated_sessions=len(nominated), hit_sessions=len(nominated & retrieved))
        for key in ("reader_failure","judge_failure"):
            metric[key] = bool(metric[key])
    results["private_score_lock"] = digest(folder/"aggregate.json")
    save(target,results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo","folder","target"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    publish(args.repo,args.folder,args.target)
