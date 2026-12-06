"""Information boundaries and controls for the development-only paired reader."""
from datetime import date
import json

import numpy as np
import pytest

from scripts import memora_paired as study
from trace_mem.data.memora import Event
from trace_mem.memora_benchmark import Question


def test_pairing_cutoff_roles_and_neighbor_isolation():
    day = date(2024, 4, 1)
    events = [Event(day,1,1,"user","A fictional project uses copper."),
              Event(day,1,2,"assistant","Consider nickel instead."),
              Event(day,2,1,"user","The older project used zinc."),
              Event(date(2025,1,1),1,3,"user","future-only-secret")]
    q = Question("private-key","forbidden-task","Which metal?",day)
    pool = study.project(events, q.as_of)
    def embed(texts):
        assert all("future-only-secret" not in t for t in texts)
        return np.ones((len(texts),2))
    packets = study.packets(q,pool,embed)
    assert packets["v5"] == packets["rag"]
    assert packets["hybrid"] == packets["temporal_reader"]
    assert all(f.predicate=="utterance" for f in packets["rag"])
    assert [f.fact_id for f in study.neighbors([pool[1]], pool)] == ["1/2","1/1"]
    class Backend:
        def generate(self, task, system, payload, validate):
            data = json.loads(payload)
            assert set(data) == {"as_of","question","columns","evidence"}
            assert all(x not in payload for x in ("private-key","forbidden-task","future-only-secret"))
            assert set(row[2] for row in data["evidence"]) == {"user","assistant"}
            validate("UNKNOWN")
            return "UNKNOWN."
    assert study.generate(Backend(),q,packets["hybrid"]) is None


def test_changed_prediction_lock_rejected_before_reading_rubric(tmp_path):
    (tmp_path/"predictions.json").write_text("{}")
    (tmp_path/"lock.json").write_text(json.dumps(dict(sha256="wrong",phase=0)))
    with pytest.raises(ValueError,match="after lock"):
        study.score(tmp_path,tmp_path,tmp_path,0)
