from datetime import date
from decimal import Decimal
import json

from scripts.attributed_evidence import controls, coverage, exact, quantities, request
from trace_mem.data.memora import Event


def event(session, turn, text, role="user"):
    return Event(date(2024, 5, 1), session, turn, role, text)


def test_expressions_and_source_boundaries():
    assert quantities("12,500 steps and $45.10.", "steps") == [12500]
    assert quantities("$45.10 and $1,050.", "dollars") == [Decimal("45.10"), 1050]
    assert not quantities("2.5 steps, -40 steps and 5 footsteps", "steps")
    assert not quantities("$10,00", "dollars")
    turns = [event(1, 1, "$4 and $5"), event(1, 2, "$6"), event(1, 3, "$8"),
             event(2, 1, "$7", "assistant"), event(3, 1, "$9")]
    rows = controls(turns, "dollars")
    assert [(e.session_id, v) for e, v in rows] == [(1, 6), (3, 9)]
    empty = json.loads(request(rows, "dollars", "withheld"))["records"]
    assert empty == [dict(session=1, turn=2, text=None), dict(session=3, turn=1, text="$9")]
    observed = coverage(turns, {(2, 6), (1, 6), (3, 5)}, "dollars")
    assert observed["session_hits"] == 3 and observed["literal_hits"] == 1
    assert not observed["all_pairs"]


def test_exact_arithmetic_scoring_and_abstentions():
    assert exact("1,400.50", Decimal("1400.5"), False)
    assert not exact("1400 and another 0.5", Decimal("1400.5"), False)
    assert exact("unknown", 0, True)
    assert not exact("0", 0, True)
