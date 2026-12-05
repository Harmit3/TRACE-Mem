"""Chronological change localization on a pinned public repository (offline except local Ollama)."""
import argparse
from collections import Counter, defaultdict
import json
from math import log1p
from pathlib import Path
import random
import re
import subprocess
import time
from urllib.request import build_opener, ProxyHandler, Request

import numpy as np
from sklearn.linear_model import LogisticRegression

HEAD = "00fadb8904387158ce6e9aa1573be770446895c1"
MODEL = "qwen2.5:7b-instruct-q4_K_M"

FEATURES = {"learned": [0, 1, 2, 3], "lexical_only": [0, 3], "history_only": [1, 2]}


def terms(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args], encoding="utf-8", errors="strict")


def history(repo, head=HEAD, package="click"):
    # No path filter: even zero-target transitions count toward the time split.
    raw = git(repo, "log", "--first-parent", "--max-count=600", "--format=@@%H%x09%s",
              "--diff-merges=first-parent", "--no-renames", "--name-status", head)
    module = re.compile(rf"src/{re.escape(package)}/[^/]+\.py$")
    events = []
    for line in raw.splitlines():
        if line.startswith("@@"):
            sha, subject = line[2:].split("\t", 1)
            events.append((sha, subject, {}))
        elif "\t" in line:
            action, path = line.split("\t", 1)
            if module.fullmatch(path):
                events[-1][2][path] = action
    events.reverse()
    if len(events) != 600:
        raise ValueError("Incomplete first-parent history")
    files = git(repo, "ls-tree", "-r", "--name-only", events[0][0] + "^1", f"src/{package}")
    return events, {p for p in files.splitlines() if module.fullmatch(p)}


def rank(scores):
    return sorted(scores, key=lambda p: (-scores[p], p))


def features(paths, postings, last, counts, step, subject):
    query = set(terms(subject))
    docs = {p: postings[p] + Counter(terms(Path(p).stem)) for p in paths}
    lengths = {p: d.total() for p, d in docs.items()}
    avg = sum(lengths.values()) / max(len(paths), 1) or 1
    df = Counter(t for d in docs.values() for t in query.intersection(d))
    bm25 = {}
    for p, doc in docs.items():
        norm = 1.2 * (0.25 + 0.75 * lengths[p] / avg)
        bm25[p] = sum(log1p((len(paths) - df[t] + 0.5) / (df[t] + 0.5))
                      * 2.2 * doc[t] / (doc[t] + norm) for t in sorted(query))
    lexical = rank(bm25)
    recent = rank({p: last.get(p, -1) for p in paths})
    freq = rank({p: counts[p] for p in paths})
    fusion = rank({p: 1 / (61 + lexical.index(p)) + 1 / (61 + recent.index(p)) for p in paths})
    x = [[1 / (1 + lexical.index(p)), 1 / (step - last[p]) if p in last else 0,
          log1p(counts[p]), len(query.intersection(terms(Path(p).stem)))] for p in paths]
    return x, dict(bm25=lexical, recent=recent, frequency=freq, fusion=fusion)


def metrics(order, gold):
    ranks = [i + 1 for i, p in enumerate(order) if p in gold]
    return {"top1": int(1 in ranks), "hit3": int(min(ranks) <= 3),
            "recall3": sum(r <= 3 for r in ranks) / len(gold), "mrr": 1 / min(ranks)}


def local_choice(subject, candidates):
    prompt = ("Which module is most likely to require a change for the task below? "
              "Return one candidate number only.\nTask: " + subject + "\n" +
              "\n".join(f"{i}. {p}" for i, p in enumerate(candidates, 1)))
    client = build_opener(ProxyHandler({}))
    data = dict(model=MODEL, prompt=prompt, stream=False,
                options=dict(temperature=0, seed=73, num_predict=12, num_ctx=2048))
    start = time.perf_counter()
    try:
        req = Request("http://127.0.0.1:11434/api/generate", json.dumps(data).encode(),
                      {"Content-Type": "application/json"})
        with client.open(req, timeout=120) as response:
            out = json.load(response)
        match = re.fullmatch(r"\s*([1-6])\s*", out["response"])
        idx = int(match[1]) if match else 0
        value = candidates[idx - 1] if 0 < idx <= len(candidates) else None
        return dict(selected=value, input=out["prompt_eval_count"], output=out["eval_count"],
                    seconds=time.perf_counter()-start)
    except (OSError, ValueError, KeyError) as e:
        return dict(selected=None, error=type(e).__name__, seconds=time.perf_counter()-start)


def run(repo, live):
    events, paths = history(repo)
    postings, counts, last = defaultdict(Counter), Counter(), {}
    train_x, train_y, models, rows = [], [], {}, []
    train_tasks = 0
    for step, (sha, subject, changes) in enumerate(events):
        if step == 400:
            for name, cols in FEATURES.items():
                models[name] = LogisticRegression(class_weight="balanced", random_state=73,
                                                  max_iter=1000).fit(np.array(train_x)[:, cols], train_y)
        files = sorted(paths)
        start = time.perf_counter_ns()
        x, orders = features(files, postings, last, counts, step, subject)
        gold = paths.intersection(changes)
        if gold and step < 400:
            train_tasks += 1
            train_x.extend(x)
            train_y.extend(int(p in gold) for p in files)
        elif gold:
            for name, cols in FEATURES.items():
                scores = models[name].decision_function(np.array(x)[:, cols])
                orders[name] = rank(dict(zip(files, scores)))
            elapsed = time.perf_counter_ns() - start
            row = dict(sha=sha, step=step, target_count=len(gold), ranking_ns=elapsed,
                       scores={n: metrics(o, gold) for n, o in orders.items()})
            if live and len(rows) < 12:
                candidates = orders["fusion"][:6]
                choice = local_choice(subject, candidates)
                row["qwen"] = dict(**choice, correct=int(choice["selected"] in gold),
                                   reachable=int(bool(gold.intersection(candidates))))
            rows.append(row)
        for p, action in changes.items():
            if action == "D":
                paths.discard(p)
                postings.pop(p, None)
                counts.pop(p, None)
                last.pop(p, None)
            else:
                paths.add(p)
                postings[p].update(terms(subject))
                counts[p] += 1
                last[p] = step
    names = rows[0]["scores"]
    means = {n: {k: float(np.mean([r["scores"][n][k] for r in rows]))
                 for k in names[n]} for n in names}
    diffs = [r["scores"]["learned"]["recall3"] - r["scores"]["fusion"]["recall3"] for r in rows]
    rng = random.Random(73)
    draws = []
    for _ in range(2000):
        sample = []
        while len(sample) < len(diffs):
            start = rng.randrange(len(diffs)-4)
            sample.extend(diffs[start:start+5])
        draws.append(np.mean(sample[:len(diffs)]))
    return dict(commits=[e[0] for e in events], train_tasks=train_tasks, train_pairs=len(train_y),
                rows=rows, means=means, paired_recall_delta=float(np.mean(diffs)),
                interval=np.quantile(draws,[.025,.975]).tolist(),
                weights={n:m.coef_[0].tolist() for n,m in models.items()},
                intercepts={n:float(m.intercept_[0]) for n,m in models.items()},
                final_postings_json_bytes=len(json.dumps(postings,sort_keys=True).encode()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output path")
    result = run(args.repo, args.live)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print("Training tasks:",result["train_tasks"],"Evaluation:",len(result["rows"]))
    print(json.dumps(result["means"],indent=2))
