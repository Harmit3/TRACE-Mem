from datetime import date, timedelta
from decimal import Decimal

import pytest

from trace_mem.clause_attribution import select_spans
from trace_mem.data.memora import Event


DAY = date(2025, 4, 1)


def run(events, **kwargs):
    return select_spans(events, "food", DAY, DAY, **kwargs)


def test_source_offsets_and_correction_chain():
    text = "I bought lunch for $3.10 receipt #aa. I paid $4 for tea."
    events = [Event(DAY, 2, 9, "user", text),
              Event(DAY, 3, 1, "user", "Correction: receipt #aa was $5.")]
    rows, _, truncated = run(events)
    assert not truncated
    assert [r.amount for r in rows] == [Decimal(4), Decimal(5)]
    assert text[rows[0].begin:rows[0].end] == "I paid $4 for tea."
    sid, turn, begin, end = rows[1].previous[0]
    assert (sid, turn, text[begin:end]) == (2, 9, "I bought lunch for $3.10 receipt #aa.")


def test_role_cutoff_duplicate_conflict_and_packet_bytes():
    e = Event(DAY, 3, 2, "user", "I paid $5 for lunch.")
    rows, size, _ = run([e, e, Event(DAY, 1, 1, "assistant", e.message),
                         Event(DAY + timedelta(days=1), 2, 3, "user", e.message)])
    assert len(rows) == 1
    assert run([e], limit=size - 1) == ([], 2, True)
    with pytest.raises(ValueError, match="Conflicting"):
        run([e, Event(DAY, 3, 2, "user", "I bought tea for $7.")])
