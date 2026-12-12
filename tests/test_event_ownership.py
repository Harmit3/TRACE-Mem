from datetime import date, timedelta
from decimal import Decimal

import pytest

from trace_mem.data.memora import Event
from trace_mem.event_ownership import literal_candidates


DAY = date(2025, 4, 1)


def test_context_is_causal_and_source_offsets_are_exact():
    earlier = Event(DAY, 1, 1, "user", "Lunch was great.")
    current = Event(DAY, 1, 3, "user", "It cost $7.50 and $7.50.")
    assistant = Event(DAY, 1, 2, "assistant", "It cost $99.")
    future = Event(DAY + timedelta(days=1), 2, 1, "user", "$100")
    rows = list(literal_candidates(
        [future, current, assistant, earlier, current], "food", DAY, DAY))
    assert len(rows) == 2
    assert all(r.amount == Decimal("7.50") for r in rows)
    assert all(r.prior_user_messages == (earlier.message,) for r in rows)
    assert all(current.message[r.begin:r.end] == "$7.50" for r in rows)
    assert rows[0].begin != rows[1].begin


def test_conflicting_source_is_rejected():
    a = Event(DAY, 1, 1, "user", "$5")
    b = Event(DAY, 1, 1, "user", "$6")
    with pytest.raises(ValueError, match="Conflicting"):
        list(literal_candidates([a, b], "food", DAY, DAY))


def test_zero_context():
    a = Event(DAY, 1, 1, "user", "Earlier")
    b = Event(DAY, 1, 2, "user", "100 steps")
    rows = list(literal_candidates([a, b], "steps", DAY, DAY, context_turns=0))
    assert rows[0].prior_user_messages == ()
