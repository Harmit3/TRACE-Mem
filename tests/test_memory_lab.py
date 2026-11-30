from datetime import date
import sqlite3

import pytest
from trace_mem.time_lab import setup,trajectory,evaluate


class Probe:
    def __init__(self):
        self.payload=None
    def select(self, task, system, payload, count):
        self.payload=payload
        return {}
    def stats(self):
        return {"input_tokens":0,"output_tokens":0}


def test_custom_expected_never_reaches_inference(tmp_path):
    path=setup(tmp_path,23,100,"year","Fictional project uses coral twine.")
    backend=Probe()
    r=evaluate(path,dict(task="custom",question="What twine?",mode="trace",expected="secret-marker"),backend)
    assert r["passed"] is None and r["expected"] is None
    assert "secret-marker" not in str(backend.payload)
    assert "MICA" not in str(r) and "MICA" not in str(backend.payload)
    assert r["messages"]==101 and r["storageBytes"]>0


def test_clock_eligibility_and_seeded_variation(tmp_path):
    path=setup(tmp_path,24,1000,"10years")
    r=evaluate(path,dict(task="historical",mode="standard"),Probe())
    assert r["questionDate"]=="2000-01-01"
    assert all(not entry["eligible"] for entry in r["timeline"] if entry["observed"]>r["questionDate"])
    assert len([e for e in r["timeline"] if e["category"]=="residence"])==3
    assert list(trajectory(24,100,"month"))==list(trajectory(24,100,"month"))
    assert list(trajectory(24,100,"month"))!=list(trajectory(23,100,"month"))
    with pytest.raises(ValueError):
        setup(tmp_path,42,999999,"month")
