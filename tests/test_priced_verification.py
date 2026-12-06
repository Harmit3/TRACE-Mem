"""Regression checks for the frozen cost and information boundaries."""
import json
from pathlib import Path

from scripts.priced_verification import PRICE, evaluate, schedule


def test_label_blind_schedules_and_accounting():
    dev=json.loads(Path("research/source_interventions/click.json").read_bytes())["rows"]
    rows=dev[48:]
    ids, predicted, _=schedule(dev,[r["features"] for r in rows])
    assert min(predicted)>=1
    assert set(ids["priced"]).issubset({i for i in range(len(rows))}) and len(ids["priced"])<=len(rows)//3
    for name in ("random","earliest","low_margin_exact","exact_online"):
        assert len(set(ids[name]))==len(rows)//3
    changed=[dict(r, gold=["never-correct"], input=0, output=0) for r in rows]
    assert evaluate(changed,dev)["schedules"]==ids
    scored=evaluate(rows,dev)["policies"]
    for item in scored.values():
        assert item["net_vs_zero"]==item["gains"]-item["harms"]-PRICE*item["tokens"]
