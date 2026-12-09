from datetime import date, timedelta
from decimal import Decimal
import json

import pytest

from trace_mem.data.memora import Event
from trace_mem.event_quantities import select_events


DAY = date(2025, 5, 3)


def msg(i, text, day=DAY, role="user"):
    return Event(day, i, 1, role, text)


def result(rows, inventory=None, **kwargs):
    return select_events(rows, "food", DAY, DAY, expected_sources=inventory, **kwargs)


def test_decimal_sum_identity_correction_and_duplicate_delivery():
    a = msg(1, "I paid $1.10 for lunch receipt #one.")
    b = msg(2, "I bought lunch for $1.10 receipt #two.")
    c = msg(3, "Correction: receipt #one was $2.20.")
    r = result([a, b, a, c], {(1, 1), (2, 1), (3, 1)})
    assert r["total"] == Decimal("3.30")
    assert r["records"][-1].previous == ((1, 1),)
    assert result([a, b], {(1, 1), (2, 1)})["total"] == Decimal("2.20")


def test_missing_evidence_including_unverified_empty_inventory():
    a = msg(1, "I spent $8 on food.")
    assert result([a], {(1, 1), (2, 1)})["total"] is None
    assert result([a])["total"] is None
    assert result([], set())["total"] == 0
    assert result([])["total"] is None
    assert result([a], {(1, 1)}, limit=2)["total"] is None


def test_decimal_sum_keeps_cents_beyond_default_precision():
    rows = [msg(1, "I paid $99999999999999999999999999999.99 for food."),
            msg(2, "I paid $0.02 for lunch.")]
    assert result(rows, {(1, 1), (2, 1)})["total"] == Decimal("100000000000000000000000000000.01")


def test_conflicts_and_uncertain_repetitions_abstain():
    a = msg(1, "I paid $5 for lunch, receipt #t.")
    for b in (msg(2, "I paid $9 for lunch, receipt #t."),
              msg(2, "Maybe a correction: receipt #t was $9."),
              msg(2, "Correction: receipt #unknown was $9."),
              msg(1, "I paid $6 for lunch, receipt #t.")):
        assert result([a, b], {(1, 1)})["total"] is None
    assert result([msg(1, "I bought lunch for $4."), msg(2, "I bought lunch for $4.")],
                  {(1, 1)})["total"] is None


def test_filters_attribution_dates_unit_category_and_proposals():
    data = [msg(1, "She paid $4 for dinner."), msg(2, "If I bought lunch for $7 that would be fine."),
            msg(3, "I paid $100 for a phone."), msg(4, "I spent $2 on food yesterday."),
            msg(5, "I bought lunch for $4.", role="assistant"),
            msg(6, "I paid $5 for lunch.", DAY + timedelta(days=1)),
            msg(7, "I bought lunch for $4 on 2025-04-29."),
            msg(8, "I spent $2.35 on food."), msg(9, "I took 3,001 steps.")]
    assert result(data, {(8, 1)})["total"] == Decimal("2.35")
    assert select_events(data, "steps", DAY, DAY, expected_sources={(9, 1)})["total"] == 3001


def test_orphan_correction_and_multiple_amounts_cannot_manufacture_a_total():
    assert result([msg(1, "Correction: receipt #no was $8.")], set())["total"] is None
    assert result([msg(1, "I spent $4 on lunch and $6 on coffee.")], set())["total"] is None


def test_file_query_requires_a_separate_inventory(tmp_path):
    from scripts.event_quantity_pilot import source_query
    path = tmp_path / "fiction.json"
    data = dict(unit="steps", start=str(DAY), end=str(DAY), events=[
        dict(date=str(DAY), role="user", session=1, turn=1, message="I walked 417 steps.")])
    path.write_text(json.dumps(data))
    assert source_query(path)["status"] == "insufficient evidence"
    data["expected_sources"] = [[1, 1]]
    path.write_text(json.dumps(data))
    assert source_query(path)["total"] == "417"
    data["expected_sources"] = [[True, 1]]
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        source_query(path)
