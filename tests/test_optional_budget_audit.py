"""Independent audit using multivariate hypergeometric counts rather than the JS recurrence."""
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
import json
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research"
ARCHIVE = json.loads((DATA / "optional_budget_audit/results.json").read_text())


def distribution(rewards, k, observed):
    g, h = rewards.count(1), rewards.count(-1)
    ties = len(rewards) - g - h
    counts = Counter()
    for wins in range(min(k, g) + 1):
        for losses in range(min(k - wins, h) + 1):
            rest = k - wins - losses
            if rest <= ties:
                counts[wins-losses] += comb(g,wins)*comb(h,losses)*comb(ties,rest)
    total = comb(len(rewards), k)
    assert sum(counts.values()) == total
    def part(predicate):
        return float(Fraction(sum(c for v,c in counts.items() if predicate(v)), total))
    return dict(subsets=total, min_net=min(counts), max_net=max(counts),
                expected_net=float(Fraction(sum(v*c for v,c in counts.items()),total)),
                prob_improve=part(lambda v:v>0), prob_harm=part(lambda v:v<0),
                prob_at_least_observed=part(lambda v:v>=observed))


@pytest.mark.parametrize("name", ["requests","werkzeug"])
def test_independent_reconstruction(name):
    folder = DATA / "source_interventions"
    source = json.loads((folder / (name+".json")).read_text())
    if name == "requests":
        rows, replay = source["rows"], json.loads((folder/"transfer.json").read_text())
    else:
        rows, replay = source["data"]["rows"], source["transfer"]
    n = len(rows)
    cap = n//3
    base = sum(r["base"] in r["gold"] for r in rows)
    gains = {i for i,r in enumerate(rows) if r["alternate"] in r["gold"] and r["base"] not in r["gold"]}
    harms = {i for i,r in enumerate(rows) if r["alternate"] not in r["gold"] and r["base"] in r["gold"]}
    rewards = [int(i in gains)-int(i in harms) for i in range(n)]
    def summary(ids):
        win, lose = len(gains.intersection(ids)), len(harms.intersection(ids))
        return dict(ids=ids, calls=len(ids), gains=win, harms=lose, correct=base+win-lose,
                    tokens=sum(rows[i]["input"]+rows[i]["output"] for i in ids))
    fixed = {k:summary(v) for k,v in replay["schedules"].items()}
    positive = [i for i,s in enumerate(replay["ev"]) if s>0]
    seq = fixed["sequential"]
    optional = summary(positive[:cap])
    expected = dict(n=n, cap=cap, base=base, positive_scores=len(positive),
                    cohort_rewards=dict(gains=len(gains),harms=len(harms)),fixed=fixed,
                    positive_only=optional, clipped_sequential=summary([i for i in seq["ids"] if i in positive]),
                    nonpositive_sequential=summary([i for i in seq["ids"] if i not in positive]),
                    random_matched_cap=distribution(rewards,cap,seq["correct"]-base),
                    random_matched_positive=distribution(rewards,optional["calls"],optional["correct"]-base),
                    oracle_at_most_cap=base+min(cap,len(gains)))
    assert expected == ARCHIVE[name]


@pytest.mark.skipif(not shutil.which("node"),reason="Node.js CLI unavailable")
def test_node_cli_matches_archive():
    live=json.loads(subprocess.check_output(["node",ROOT/"scripts/research_optional_budget.cjs",ROOT]))
    assert live == {k:ARCHIVE[k] for k in ("requests","werkzeug")}
