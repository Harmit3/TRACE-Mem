"""Exercise the unmodified standalone PR 70 executable with tiny pinned inputs."""
from hashlib import sha1
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node CLI unavailable")


def invoke(directory, rewards, scores, fault=None):
    n = len(rewards)
    k = n // 3
    rows = [dict(base="a", alternate="b", gold=[{1:"b", 0:"c", -1:"a"}[r]],
                 input=10, output=2, valid=True) for r in rewards]
    schedules = {name:list(range(k)) for name in
                 ("random", "earliest", "margin", "batch", "sequential", "downstream")}
    schedules.update(zero=[], all=list(range(n)))
    policies = {}
    for name, indices in schedules.items():
        delta = [rewards[i] for i in indices]
        policies[name] = dict(calls=len(delta), gains=delta.count(1), harms=delta.count(-1),
                              correct=rewards.count(-1)+sum(delta),
                              input=10*len(delta), output=2*len(delta))
    if fault == "duplicate":
        schedules["random"] = [0, 0]
    if fault == "budget":
        schedules["margin"] = []
    if fault == "index":
        schedules["batch"][0] = n
    if fault == "overflow":
        rows[0]["input"] = 2**53-1
    if fault == "score":
        scores[0] = "unknown"
    if fault == "invalid":
        rows[0]["valid"] = False
    replay = dict(ev=scores, schedules=schedules, policies=policies)
    files = {"requests":dict(rows=rows), "transfer":replay,
             "werkzeug":dict(data=dict(rows=rows), transfer=replay)}
    inputs = []
    for name, value in files.items():
        path = f"research/source_interventions/{name}.json"
        raw = json.dumps(value).encode()
        target = directory/path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        blob = sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
        inputs.append(dict(path=path, blob="wrong" if fault == "hash" else blob))
    dest = directory/"research/optional_budget_audit/results.json"
    dest.parent.mkdir()
    dest.write_text(json.dumps(dict(inputs=inputs)))
    return subprocess.run(["node", ROOT/"scripts/research_optional_budget.cjs", directory],
                          capture_output=True, text=True)


@pytest.mark.parametrize("rewards,scores", [
    ([1],[1]), ([0]*6,[-1]*6), ([-1]*6,[1]*6),
    ([1,-1,0,1,-1,0,1],[0,1,-1,0,0,-2,0])])
def test_exact_against_enumerated_subsets(tmp_path, rewards, scores):
    proc = invoke(tmp_path, rewards, scores)
    assert proc.returncode == 0, proc.stderr
    for cohort in json.loads(proc.stdout).values():
        for field, policy in (("random_matched_cap", cohort["fixed"]["sequential"]),
                              ("random_matched_positive", cohort["positive_only"])):
            nets = [sum(subset) for subset in combinations(rewards, policy["calls"])]
            obs = policy["correct"]-rewards.count(-1)
            assert cohort[field] == dict(subsets=len(nets), min_net=min(nets), max_net=max(nets),
                expected_net=sum(nets)/len(nets), prob_improve=sum(x>0 for x in nets)/len(nets),
                prob_harm=sum(x<0 for x in nets)/len(nets),
                prob_at_least_observed=sum(x>=obs for x in nets)/len(nets))


@pytest.mark.parametrize("fault,message", [
    ("duplicate","invalid schedule"), ("budget","incorrect archived budget"),
    ("index","invalid schedule"), ("score","invalid score vector"),
    ("overflow","token total overflow"), ("invalid","invalid inference"),
    ("hash","Input differs from frozen Git blob")])
def test_fail_closed(tmp_path, fault, message):
    proc = invoke(tmp_path, [1,-1,0]*2, [1]*6, fault)
    assert proc.returncode != 0 and message in proc.stderr and not proc.stdout.strip()
