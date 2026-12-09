"""Run an offline event retrieval demo or reproduce the six-question development pilot."""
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
from trace_mem.data.memora import Event
from trace_mem.event_quantities import Quantity, exact_sum, pack, select_events, values


ARMS = ("hybrid_literals", "history_literals", "event_selector")


def literals(events, unit):
    records = [Quantity(e.session_id, e.turn, e.observed_on, amount)
               for e in events if e.role == "user" for amount in values(e.message, unit)]
    return pack(records)


def project(records, size, total=None, reasons=()):
    return dict(records=[r.wire() for r in records], bytes=size, complete=total is not None,
                subtotal=str(exact_sum(r.amount for r in records)), reasons=list(reasons))


def predict(repo, packets):
    predictions = {}
    for name, index, q, label, history in cases(repo):
        unit = "food" if label == "dollars" else "steps"
        end = q.as_of
        start = end - timedelta(days=6)
        eligible = [e for e in history if start <= e.observed_on <= end]
        sources = {(e.session_id, e.turn): e for e in eligible}
        refs = packets[name][q.identifier]["hybrid"]["refs"]
        packet = [sources[tuple(ref)] for ref in refs if tuple(ref) in sources]
        arms = {}
        for arm, pool in (("hybrid_literals", packet), ("history_literals", eligible)):
            records, size, truncated = literals(pool, unit)
            arms[arm] = project(records, size, reasons=["packet limit"] if truncated else [])
        result = select_events(history, unit, start, end)
        arms["event_selector"] = project(result["records"], result["bytes"], result["total"], result["reasons"])
        predictions[f"{name}/{index}"] = arms
    return predictions


def score(repo, path, lock):
    if digest(path) != lock:
        raise ValueError("Prediction lock mismatch")
    predictions = json.loads(path.read_bytes())
    summary = {arm: Counter() for arm in ARMS}
    expected = set()
    for name, index, q, label, _ in cases(repo):
        case = f"{name}/{index}"
        expected.add(case)
        source = json.loads(rubric(repo / "data/weekly" / name).read_bytes())["questions"]["reasoning"][index]
        if source["question_id"] != q.identifier or set(predictions[case]) != set(ARMS):
            raise ValueError("Unpaired case")
        field, key = ("food_expenses", "amount") if label == "dollars" else ("step_data", "step_count")
        annotations = source["memory_evidence"][field]
        target = {(row["session_id"], Decimal(str(row[key]))) for row in annotations}
        total = exact_sum(Decimal(str(row[key])) for row in annotations)
        for arm, row in predictions[case].items():
            selected = {(r[0], Decimal(r[3])) for r in row["records"]}
            summary[arm].update(questions=1, nominations=len(target), selected=len(selected),
                                hits=len(target & selected), exact_subtotals=int(Decimal(row["subtotal"]) == total),
                                complete_answers=int(row["complete"]), bytes=row["bytes"], records=len(row["records"]))
    if set(predictions) != expected:
        raise ValueError("Unexpected cases")
    return summary


def demo():
    day = date(2025, 4, 10)
    first = Event(day, 1, 1, "user", "I paid $8.20 for lunch, receipt #A.")
    second = Event(day, 2, 1, "user", "I spent $4.30 on coffee, receipt #B.")
    change = Event(day, 3, 1, "user", "Correction: receipt #A was $9.20.")
    expected = {(1, 1), (2, 1), (3, 1)}
    for title, events in (("complete", [first, first, second, change]), ("missing", [first, change])):
        result = select_events(events, "food", day, day, expected_sources=expected)
        print(json.dumps(dict(scenario=title, total=str(result["total"]) if result["total"] is not None else None,
                              reasons=result["reasons"], evidence=[r.wire() for r in result["records"]])))


def source_query(path):
    """Read one explicitly supplied source file. Never scan a private profile."""
    request = json.loads(path.read_text(encoding="utf-8-sig"))
    events = []
    for row in request["events"]:
        if (row["role"] not in ("user", "assistant") or not isinstance(row["message"], str)
                or any(type(row[k]) is not int or row[k] < 1 for k in ("session", "turn"))):
            raise ValueError("Each turn needs a speaker, text, and positive integer session and turn IDs")
        events.append(Event(date.fromisoformat(row["date"]), row["session"], row["turn"],
                            row["role"], row["message"]))
    inventory = request.get("expected_sources")
    if inventory is not None:
        if not isinstance(inventory, list) or any(
                not isinstance(ref, list) or len(ref) != 2 or
                any(type(n) is not int or n < 1 for n in ref) for ref in inventory):
            raise ValueError("expected_sources must list pairs of positive integer IDs")
        inventory = {tuple(ref) for ref in inventory}
    result = select_events(events, request["unit"], date.fromisoformat(request["start"]),
                           date.fromisoformat(request["end"]), expected_sources=inventory)
    total = result["total"]
    return dict(status="insufficient evidence" if total is None else "complete",
                total=None if total is None else str(total), reasons=result["reasons"],
                evidence=[r.wire() for r in result["records"]])


def main(repo, packets, run):
    check_revision(repo)
    expected = json.loads((ROOT / "research/session_recall/aggregate.json").read_bytes())["lock"]
    if digest(packets) != expected:
        raise ValueError("Expected the frozen retrieval packets")
    folder = (ROOT / "results" / run).resolve()
    if folder.parent != ROOT / "results":
        raise ValueError("Use a fresh run inside results")
    folder.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    path = folder / "predictions.json"
    save(path, predict(repo, json.loads(packets.read_bytes())))
    seconds = perf_counter() - start
    save(folder / "lock.json", dict(sha256=digest(path)))
    lock = json.loads((folder / "lock.json").read_bytes())["sha256"]
    metrics = score(repo, path, lock)
    save(folder / "aggregate.json", dict(metrics=metrics, shared_prediction_seconds=seconds,
         model_calls=0, generation_tokens=0, data_revision=REV, previous_packet_lock=expected,
         prediction_lock=lock))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo")
    query = commands.add_parser("query")
    query.add_argument("source_file", type=Path)
    pilot = commands.add_parser("pilot")
    pilot.add_argument("repo", type=Path)
    pilot.add_argument("packets", type=Path)
    pilot.add_argument("run")
    args = parser.parse_args()
    if args.command == "demo":
        demo()
    elif args.command == "query":
        try:
            print(json.dumps(source_query(args.source_file), indent=2))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            parser.error(str(exc))
    else:
        main(args.repo.resolve(), args.packets, args.run)
