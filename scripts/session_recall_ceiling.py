"""Post-lock scoring only: decompose missed session nominations at the frozen packet budget."""
import argparse
import json
from pathlib import Path

from scripts.session_recall import (PERSONAS, ROOT, SELECT, check_revision, digest, nominations,
                                    questions, record_width, replay, rubric, save, score)


def capacity(events, as_of, targets):
    widths = {}
    for e in events:
        if e.session_id in targets and e.observed_on <= as_of:
            width = record_width(e)
            widths[e.session_id] = min(widths.get(e.session_id, width), width)
    # The cheapest single turn from each nominated session maximizes the number of
    # session hits achievable with this packet format. This uses scoring labels.
    size, count = 2, 0
    for width in sorted(widths.values())[:8]:
        size += width + int(count > 0)
        if size > 3000:
            break
        count += 1
    return len(widths), count


def audit(repo, run):
    check_revision(repo)
    folder = (ROOT / "results" / run).resolve()
    if folder.parent != ROOT / "results":
        raise ValueError("Expected a local run")
    path = folder / "predictions.json"
    lock = json.loads((folder / "lock.json").read_bytes())["sha256"]
    primary = score(repo, path, lock)
    answers = json.loads(path.read_bytes())
    counts = dict(nominations=0, unavailable_by_cutoff=0, excluded_by_budget=0,
                  attainable_but_missed=0, retrieved=0, questions_with_attainable_evidence=0)
    for name in PERSONAS:
        history = repo / "data/weekly" / name
        groups = json.loads(rubric(history).read_bytes())["questions"]
        events = list(replay(history))
        refs = {groups[t][i]["question_id"]: nominations(groups[t][i]["memory_evidence"])
                for t, indices in SELECT.items() for i in indices}
        for q in questions(rubric(history), SELECT):
            target = refs[q.identifier]
            eligible, possible = capacity(events, q.as_of, target)
            selected = {sid for sid, _ in answers[name][q.identifier]["diverse"]["refs"]}
            hits = len(selected & target)
            if hits > possible:
                raise ValueError("Locked result exceeds packet capacity")
            counts["nominations"] += len(target)
            counts["unavailable_by_cutoff"] += len(target) - eligible
            counts["excluded_by_budget"] += eligible - possible
            counts["attainable_but_missed"] += possible - hits
            counts["retrieved"] += hits
            counts["questions_with_attainable_evidence"] += possible > 0
    if counts["retrieved"] != primary["overall"]["diverse"]["hits"]:
        raise ValueError("Mismatch with locked primary score")
    save(folder / "ceiling.json", dict(counts, prediction_lock=digest(path)))
    print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("run")
    options = parser.parse_args()
    audit(options.repo.resolve(), options.run)
