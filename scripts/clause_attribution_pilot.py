"""Frozen development comparison of turn- and clause-level numeric evidence selection."""
import argparse
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
from time import perf_counter

from scripts.attributed_evidence import cases
from scripts.memora_seven import REV, ROOT, digest, rubric, save
from scripts.session_recall import check_revision
from trace_mem.clause_attribution import select_spans
from trace_mem.data.memora import Event
from trace_mem.event_quantities import exact_sum, select_events

STUDY = ROOT / "research/clause_attribution"
ARMS = ("whole", "clauses", "expanded")


def predictions(events, unit, start, end):
    base = select_events(events, unit, start, end)
    packets = {"whole": (base["records"], base["bytes"])}
    for arm in ARMS[1:]:
        rows, size, _ = select_spans(events, unit, start, end, expanded=arm == "expanded")
        packets[arm] = rows, size
    return {a: {"records": [r.wire() for r in rows], "bytes": size}
            for a, (rows, size) in packets.items()}


def predict(repo):
    fictional, weekly = {}, {}
    day = date(2025, 2, 10)
    for name, unit, message in json.loads((STUDY / "messages.json").read_bytes()):
        fictional[name] = predictions([Event(day, 1, 1, "user", message)], unit, day, day)
    for persona, index, q, label, history in cases(repo):
        unit = "food" if label == "dollars" else "steps"
        weekly[f"{persona}/{index}"] = predictions(history, unit, q.as_of - timedelta(days=6), q.as_of)
    return {"fictional": fictional, "weekly": weekly}


def score(repo, path, lock):
    if digest(path) != lock:
        raise ValueError("Predictions changed after lock")
    data = json.loads(path.read_bytes())
    keys = json.loads((STUDY / "expected.json").read_bytes())
    if set(keys) != set(data["fictional"]):
        raise ValueError("Unpaired fictional inputs")
    fictional = {a: Counter() for a in ARMS}
    weekly = {a: Counter() for a in ARMS}
    for key, amounts in keys.items():
        wanted = Counter(map(Decimal, amounts))
        for arm in ARMS:
            packet = data["fictional"][key][arm]
            found = Counter(Decimal(r[3]) for r in packet["records"])
            fictional[arm].update(cases=1, exact=int(wanted == found), omissions=(wanted - found).total(),
                                  false_inclusions=(found - wanted).total(), bytes=packet["bytes"])
    for persona, index, q, label, _ in cases(repo):
        record = json.loads(rubric(repo / "data/weekly" / persona).read_bytes())["questions"]["reasoning"][index]
        if q.identifier != record["question_id"]:
            raise ValueError("Mismatched weekly source")
        field, value = ("food_expenses", "amount") if label == "dollars" else ("step_data", "step_count")
        annotations = record["memory_evidence"][field]
        target = {(r["session_id"], Decimal(str(r[value]))) for r in annotations}
        total = exact_sum(Decimal(str(r[value])) for r in annotations)
        for arm in ARMS:
            packet = data["weekly"][f"{persona}/{index}"][arm]
            rows = packet["records"]
            selected = {(r[0], Decimal(r[3])) for r in rows}
            weekly[arm].update(cases=1, nominations=len(target), selected=len(selected), hits=len(target & selected),
                               exact_subtotals=int(exact_sum(Decimal(r[3]) for r in rows) == total),
                               bytes=packet["bytes"])
    return dict(engineering=fictional, weekly=weekly)


def main(repo, run):
    check_revision(repo)
    folder = (ROOT / "results" / run).resolve()
    if folder.parent != ROOT / "results":
        raise ValueError("Use a fresh private run name")
    folder.mkdir(parents=True, exist_ok=False)
    path = folder / "predictions.json"
    start = perf_counter()
    save(path, predict(repo))
    seconds = perf_counter() - start
    save(folder / "lock.json", {"sha256": digest(path)})
    lock = json.loads((folder / "lock.json").read_bytes())["sha256"]
    result = score(repo, path, lock)
    save(folder / "aggregate.json", dict(**result, prediction_lock=lock, data_revision=REV,
                                         prediction_seconds=seconds, model_calls=0))
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("run")
    args = parser.parse_args()
    main(args.repo.resolve(), args.run)
