"""Matched retrieval diagnostic for three previously examined weekly Memora histories."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter

import numpy as np

from scripts.memora_seven import REV, ROOT, digest, rubric, save
from trace_mem.data.memora import replay
from trace_mem.features_v3 import CachedMiniLM, MINILM_REVISION
from trace_mem.memora_benchmark import questions
from trace_mem.passage_ranking import bm25


PERSONAS = ("financial_analyst", "software_engineer", "startup_founder")
SELECT = {task: list(range(5)) for task in ("reasoning", "remembering", "recommending")}
ARMS = ("bm25", "hybrid", "diverse", "session_fusion")


@dataclass(frozen=True)
class Document:
    key: int
    value: str


class Encoder:
    def __init__(self):
        self.model = CachedMiniLM()
        self.model.torch.set_num_threads(2)
        self.cache = {}

    def vectors(self, texts):
        missing = list(dict.fromkeys(t for t in texts if t not in self.cache))
        for start in range(0, len(missing), 16):
            batch = missing[start:start + 16]
            vectors = np.asarray(self.model(batch), dtype=np.float32)
            vectors /= np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)
            self.cache.update(zip(batch, vectors, strict=True))
        return np.stack([self.cache[t] for t in texts])


def record_width(e):
    item = [e.session_id, e.turn, e.observed_on.isoformat(), e.role, e.message]
    return len(json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def pack(events, ranking, diverse=False, limit=3000):
    refs = []
    used = set()
    size = 2  # JSON array delimiters
    for index in ranking:
        e = events[index]
        if diverse and e.session_id in used:
            continue
        cost = record_width(e) + int(bool(refs))
        if size + cost <= limit:
            refs.append([e.session_id, e.turn])
            used.add(e.session_id)
            size += cost
            if len(refs) == 8:
                break
    return {"refs": refs, "bytes": size}


def retrieve(q, history, encoder):
    events = [e for e in history if e.observed_on <= q.as_of]
    if not events:
        return {arm: pack([], []) for arm in ARMS}
    docs = [Document(i, e.message) for i, e in enumerate(events)]
    lexical = [d.key for d in bm25(q.text, docs)]
    vectors = encoder.vectors([q.text, *(e.message for e in events)])
    dense = np.argsort(-(vectors[1:] @ vectors[0]), kind="stable")
    scores = np.zeros(len(events))
    for ranking in (lexical, dense):
        for rank, index in enumerate(ranking, 1):
            scores[index] += 1 / (60 + rank)
    hybrid = np.argsort(-scores, kind="stable")
    grouped = defaultdict(list)
    for e in events:
        grouped[e.session_id].append(e.message)
    sessions = [Document(key, "\n".join(messages)) for key, messages in grouped.items()]
    bonus = {d.key: 1 / (60 + r) for r, d in enumerate(bm25(q.text, sessions), 1)}
    fused = sorted(range(len(events)), key=lambda i: -(scores[i] + bonus[events[i].session_id]))
    return dict(bm25=pack(events, lexical), hybrid=pack(events, hybrid),
                diverse=pack(events, hybrid, True), session_fusion=pack(events, fused, True))


def nominations(node):
    if isinstance(node, list):
        return set().union(*(nominations(child) for child in node))
    found = set()
    if isinstance(node, dict):
        for name, value in node.items():
            if name == "session_id":
                if type(value) is not int:
                    raise ValueError("Invalid session nomination")
                found.add(value)
            else:
                found.update(nominations(value))
    return found


def totals(rows):
    hits = sum(r["hits"] for r in rows)
    selected = sum(r["selected"] for r in rows)
    targets = sum(r["targets"] for r in rows)
    return dict(questions=len(rows), hits=hits, targets=targets, selected=selected,
                recall=hits / targets if targets else None, precision=hits / selected if selected else None,
                any_hit=sum(r["hits"] > 0 for r in rows), turns=sum(r["turns"] for r in rows),
                packet_bytes=sum(r["bytes"] for r in rows))


def contrast(pairs):
    rng = random.Random(42)
    deltas = []
    all_rows = [item for group in pairs.values() for item in group]
    for _ in range(2000):
        sample = [item for group in pairs.values() for item in rng.choices(group, k=len(group))]
        targets = sum(n for _, n in sample)
        if targets:
            deltas.append(sum(d for d, _ in sample) / targets)
    return dict(wins=sum(d > 0 for d, _ in all_rows), ties=sum(d == 0 for d, _ in all_rows),
                losses=sum(d < 0 for d, _ in all_rows),
                percentile_95=np.percentile(deltas, [2.5, 97.5]).tolist() if deltas else None)


def score(repo, path, lock):
    if digest(path) != lock:
        raise ValueError("Prediction lock mismatch")
    selections = json.loads(path.read_bytes())
    if set(selections) != set(PERSONAS):
        raise ValueError("Incomplete persona pairing")
    metrics = defaultdict(list)
    pairs = defaultdict(list)
    for name in PERSONAS:
        groups = json.loads(rubric(repo / "data/weekly" / name).read_bytes())["questions"]
        refs = {row["question_id"]: nominations(row["memory_evidence"])
                for task, indices in SELECT.items() for row in (groups[task][i] for i in indices)}
        if set(refs) != set(selections[name]) or len(refs) != 15:
            raise ValueError("Incomplete question pairing")
        for key, expected in refs.items():
            arms = selections[name][key]
            if set(arms) != set(ARMS):
                raise ValueError("Incomplete arm pairing")
            hits = {}
            for arm, packet in arms.items():
                selected = {session for session, _ in packet["refs"]}
                hits[arm] = len(selected & expected)
                metrics[arm].append(dict(persona=name, hits=hits[arm], selected=len(selected),
                                         targets=len(expected), turns=len(packet["refs"]), bytes=packet["bytes"]))
            pairs[name].append((hits["diverse"] - hits["hybrid"], len(expected)))
    return dict(overall={arm: totals(rows) for arm, rows in metrics.items()},
                by_persona={name: {arm: totals([r for r in rows if r["persona"] == name])
                                   for arm, rows in metrics.items()} for name in PERSONAS},
                diverse_minus_hybrid=contrast(pairs))


def check_revision(repo):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()
    if git("rev-parse", "HEAD") != REV or git("status", "--porcelain", "--untracked-files=all",
                                              "--", *["data/weekly/" + n for n in PERSONAS]):
        raise ValueError("Expected clean, pinned Memora development histories")


def main(repo, run):
    repo = repo.resolve()
    folder = (ROOT / "results" / run).resolve()
    if folder.parent != ROOT / "results":
        raise ValueError("Use a fresh run name under results")
    check_revision(repo)
    folder.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    encoder = Encoder()
    model_load = perf_counter() - start
    predictions = {}
    seconds = {}
    for name in PERSONAS:
        start = perf_counter()
        history = repo / "data/weekly" / name
        events = list(replay(history))
        predictions[name] = {q.identifier: retrieve(q, events, encoder)
                             for q in questions(rubric(history), SELECT)}
        seconds[name] = perf_counter() - start
    path = folder / "predictions.json"
    # Preserve the original Windows packet bytes for cross-platform lock checks.
    with path.open("x", encoding="utf-8", newline="\r\n") as handle:
        json.dump(predictions, handle, indent=2, allow_nan=False)
        handle.write("\n")
    lock = digest(path)
    save(folder / "lock.json", {"sha256": lock})
    result = score(repo, path, json.loads((folder / "lock.json").read_bytes())["sha256"])
    save(folder / "aggregate.json", dict(**result, lock=lock, data_revision=REV,
         encoder_revision=MINILM_REVISION, model_load_seconds=model_load, shared_retrieval_seconds=seconds))
    print(json.dumps(result["overall"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("run")
    options = parser.parse_args()
    main(options.repo, options.run)
