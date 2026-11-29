from datetime import date

from scripts.evaluate_universal_v4 import acquire
from trace_mem.evidence_index_v2 import Field
from trace_mem.universal_v4 import extract


def test_original_offsets_and_independent_expenses():
    msg = "🪁 " + "x" * 900 + "; I paid $3.50 for thread; I spent $2 on wax."
    found, errors = extract(msg, "chat-9/3", "user")
    assert not errors
    assert [kind for _, kind in found] == ["expense", "expense"]
    for span, _ in found:
        assert span.text == msg[span.start:span.end]
        assert span.source == "chat-9/3" and span.speaker == "user"


def test_failed_empty_and_unsupported_generation():
    class Fake:
        def __init__(self, raw):
            self.raw = raw
        def generate(self, task, system, payload, validate):
            validate(self.raw)
            return self.raw
    assert extract("Hello.", "new", "user", Fake('{"facts":[]}')) == ([], [])
    facts, failures = extract("Hello.", "new", "user", Fake('{"facts":[{"index":3,"type":"work"}]}'))
    assert not facts and failures


def test_both_layers_inherit_source_interval():
    day = date(2025, 5, 1)
    end = date(2025, 5, 9)
    source, claims = acquire([Field("reviewed", "chat-9/6", "I prefer asters.", "unused", day, day, end)])
    assert source and claims
    assert all(f.source.reference == "chat-9/6" and not f.visible_on(end) for f in source + claims)
    assert acquire([]) == ([], [])


def test_offline_adapter_contracts():
    from trace_mem.universal_providers import ollama_capabilities, structured_request
    for family in ("ollama", "openai-compatible", "anthropic", "gemini"):
        body = structured_request(family, "example", "instructions", "fictional content", {"type":"object"})
        assert "fictional content" in str(body) and "instructions" in str(body)
    assert ollama_capabilities({})["tools"] is None
    assert ollama_capabilities({"capabilities":["completion"]})["tools"] is False


def test_durable_excerpt_grants_history_and_deletion(tmp_path):
    import pytest
    from trace_mem.universal_store import ReviewedExcerpts
    s = ReviewedExcerpts(tmp_path)
    msg = "private; I prefer kites."
    s.approve("turn1#8", "speaker", msg, 9, len(msg), "2025-02-01", "2025-02-01")
    assert not s.visible("local")
    s.grant("turn1#8","local",history=True)
    s.approve("turn2", "speaker", "I prefer drums.", 0, 15, "2025-02-05", "2025-02-05", replaces="turn1#8")
    s.grant("turn2","local")
    s = ReviewedExcerpts(tmp_path)
    for structured in (False, True):
        assert s.visible("local", structured=structured)[0]["text"] == "I prefer drums."
        assert s.visible("local","2025-02-03",structured=structured)[0]["text"] == "I prefer kites."
    s.quarantine("scope-unresolved")
    assert not s.visible("local") and not s.visible("local","2025-02-03",structured=True)
    s.forget("turn1#8")
    s.resolve("scope-unresolved")
    with pytest.raises(ValueError):
        s.grant("turn1#8","local",history=True)
    s.revoke("turn2","local")
    for structured in (False, True):
        assert not s.visible("local","2025-02-03",structured=structured)
        assert not s.visible("local",structured=structured)
