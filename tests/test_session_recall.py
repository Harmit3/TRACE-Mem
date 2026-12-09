from datetime import date
import json

import numpy as np
import pytest

from scripts.session_recall import ARMS, contrast, nominations, pack, retrieve, score, totals
from scripts.session_recall_ceiling import capacity
from scripts.session_recall_reader import adjudicate, payload
from trace_mem.data.memora import Event
from trace_mem.memora_benchmark import Question


DAY = date(2024, 1, 1)


def test_packet_budget_counts_json_utf8_and_skips_oversized_turns():
    events = [Event(DAY, 1, 1, "user", "x" * 3000),
              Event(DAY, 1, 2, "assistant", 'é"'),
              Event(DAY, 1, 3, "user", "another"),
              Event(DAY, 2, 1, "user", "港")]
    wire = [[1, 2, DAY.isoformat(), "assistant", 'é"'], [2, 1, DAY.isoformat(), "user", "港"]]
    size = len(json.dumps(wire, ensure_ascii=False, separators=(",", ":")).encode())
    assert pack(events, range(4), True, size) == {"refs": [[1, 2], [2, 1]], "bytes": size}
    assert pack(events, range(4), True, size - 1)["refs"] == [[1, 2]]


def test_all_arms_respect_cutoff_before_encoding_and_turn_cap():
    events = [Event(DAY, i // 2, i % 2 + 1, "user", "example") for i in range(20)]
    events.append(Event(date(2025, 1, 1), 99, 1, "user", "later"))
    class Encoder:
        def vectors(self, texts):
            assert "later" not in texts
            return np.ones((len(texts), 1))
    q = Question("demo", "remembering", "example", DAY)
    arms = retrieve(q, events, Encoder())
    assert set(arms) == set(ARMS)
    assert all(len(p["refs"]) == 8 for p in arms.values())
    assert len({sid for sid, _ in arms["hybrid"]["refs"]}) == 4
    assert len({sid for sid, _ in arms["diverse"]["refs"]}) == 8
    assert all(p == {"refs": [], "bytes": 2} for p in retrieve(q, [], Encoder()).values())


def test_nested_nominations_and_paired_metric_denominators():
    assert nominations([{"session_id": 1}, {"nested": [{"session_id": 1}, {"session_id": 2}]}]) == {1, 2}
    with pytest.raises(ValueError):
        nominations({"session_id": True})
    rows = [dict(hits=1, targets=1, selected=2, turns=3, bytes=200),
            dict(hits=0, targets=3, selected=1, turns=1, bytes=40)]
    assert totals(rows)["recall"] == 1 / 4
    assert totals(rows)["precision"] == 1 / 3
    assert contrast({"group": [(1, 2)]}) == dict(wins=1, ties=0, losses=0, percentile_95=[0.5, 0.5])


def test_scoring_rejects_changed_lock_before_reading_reference(tmp_path):
    predictions = tmp_path / "predictions.json"
    predictions.write_bytes(b"{}")
    with pytest.raises(ValueError, match="lock"):
        score(tmp_path, predictions, "wrong")


def test_ceiling_counts_unique_eligible_sessions_and_packet_limits():
    rows = [Event(DAY, i, 1, "user", "x" * 900) for i in range(10)]
    rows += [Event(DAY, 0, 2, "user", "a"), Event(date(2025, 1, 1), 10, 1, "user", "x")]
    assert capacity(rows, DAY, set(range(12))) == (10, 4)
    short = [Event(DAY, i, 1, "user", "a") for i in range(10)]
    assert capacity(short, DAY, set(range(10))) == (10, 8)


def test_reader_sees_only_selected_text_and_checks_cutoff():
    question = Question("hidden-identifier", "reasoning", "Where is the meeting?", DAY)
    e = Event(DAY, 1, 1, "user", "A fictional town")
    lookup = {(1, 1): e, (2, 1): Event(date(2025, 1, 1), 2, 1, "user", "later")}
    request = json.loads(payload(question, [[1, 1]], lookup))
    assert set(request) == {"question", "cutoff", "columns", "evidence"}
    assert request["evidence"] == [[1, 1, DAY.isoformat(), "user", e.message]]
    with pytest.raises(ValueError, match="later"):
        payload(question, [[2, 1]], lookup)


def test_reader_score_requires_intact_answer_lock(tmp_path):
    path = tmp_path / "answers.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="lock"):
        adjudicate(tmp_path, path, "wrong", None)
