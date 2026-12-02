from dataclasses import replace
from datetime import date, timedelta
import json
import pytest

from scripts.site_pilot import SCOPE, seed
from trace_mem.context_v7 import intent, packet, respond
from trace_mem.memory import Fact, Source
from trace_mem.shared_bridge import open_shared
from trace_mem.site_assist import assist, grant_versions


def test_context_keeps_qualifiers_and_provenance():
    day = date(2024, 1, 1)
    value = "The plan might cost $99. The plan might cost $99. It was not approved."
    f = Fact("v1", "project", "plan", value, Source(day, "source-17"), day)
    raw, rows = packet("What was the original cost?", day, [f, f], representation="extractive")
    assert len(rows) == 1 and rows[0]["source"] == "source-17"
    assert rows[0]["text"] == "The plan might cost $99. [repeated 2 times] It was not approved."
    assert set(intent("What was the original cost?")) == {"historical", "numerical"}
    assert json.loads(raw)["records"] == rows
    with pytest.raises(ValueError):
        packet("?", day, [replace(f, valid_to=day)])
    with pytest.raises(ValueError):
        packet("?", day, [replace(f, source=Source(day + timedelta(days=1), "late"))])
    with pytest.raises(ValueError):
        packet("oversize", day, [], token_budget=8)
    assert respond(None, "?", day, []) == (None, [])


def test_owner_batch_is_atomic_and_scoped(tmp_path):
    store = open_shared(tmp_path / "fiction")
    seed(store)
    p = SCOPE | dict(op="candidates", question="Which venue?")
    initial = assist(store, p)["evidence"]
    assert initial
    with pytest.raises(ValueError):
        grant_versions(store, p["site"], p["project"], {"venue": [], "editor": ["stale"]})
    assert assist(store, p)["evidence"] == initial
    grant_versions(store, p["site"], p["project"], {"venue": [], "allocation": []})
    assert not assist(store, p)["evidence"]

def test_experimental_reader_rejects_custom_sources(tmp_path):
    from trace_mem.time_lab import evaluate, setup
    path = setup(tmp_path, 23, 12, "year", "Unreviewed text")
    for task in ("current", "custom"):
        with pytest.raises(ValueError, match="built-in fictional histories"):
            evaluate(path, {"mode":"v7","task":task,"question":"Which place?"}, None)
