"""Bounded source-span selection with a native schema on the Ollama wire."""
import json
from pathlib import Path

from trace_mem.providers import ChatProvider, ProviderError, http_transport
from trace_mem.universal_v4 import TYPES, clauses, classify


def selection_schema(count, *, categories=False):
    index = {"type": "integer", "enum": list(range(count))}
    item = index
    if categories:
        item = {"type": "object", "properties": {"id": index, "kind": {"type": "string", "enum": list(TYPES)}},
                "required": ["id", "kind"], "additionalProperties": False}
    return {"type": "object", "properties": {"selected": {"type": "array", "items": item, "maxItems": count}},
            "required": ["selected"], "additionalProperties": False}


def selected(raw, count, *, categories=False):
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {"selected"} or not isinstance(data["selected"], list):
        raise ValueError("invalid envelope")
    result = {}
    for row in data["selected"]:
        kind = None
        index = row
        if categories:
            if not isinstance(row, dict) or set(row) != {"id", "kind"} or row["kind"] not in TYPES:
                raise ValueError("invalid category or fields")
            index, kind = row["id"], row["kind"]
        if type(index) is not int or not 0 <= index < count or index in result:
            raise ValueError("unknown or repeated span")
        result[index] = kind
    return result


class NativeProvider(ChatProvider):
    """One serial research ledger. The schema participates in the parent's request cache key."""
    def __init__(self, config, database, *, audit=False):
        if config.backend != "ollama":
            raise ValueError("Native V5 endpoint requires local Ollama")
        self.schema = None
        self.reason = None
        def wire(url, headers, body, timeout):
            raw = http_transport(url, headers, body, timeout, diagnose_format=True)
            if audit:
                with Path(database).with_suffix(".private.jsonl").open("a", encoding="utf8") as out:
                    print(json.dumps({"format": body.get("format"), "raw": raw}), file=out)
            return raw
        super().__init__(config, database, transport=wire)

    def _request(self, task, system, payload):
        url, headers, body = super()._request(task, system, payload)
        if self.schema is not None:
            body["format"] = self.schema
        return url, headers, body

    def generate(self, task, system, payload, validate):
        self.reason = None
        def checked(raw):
            try:
                return validate(raw)
            except (TypeError, KeyError, ValueError) as exc:
                self.reason = "malformed JSON" if isinstance(exc, json.JSONDecodeError) else str(exc)
                raise
        try:
            return super().generate(task, system, payload, checked)
        except ProviderError as exc:
            if not self.reason:
                self.reason = str(exc)
            raise

    def select(self, task, system, payload, count, *, categories=False):
        self.schema = selection_schema(count, categories=categories)
        parse = lambda raw: selected(raw, count, categories=categories)
        try:
            return parse(self.generate(task, system, json.dumps(payload), parse))
        finally:
            self.schema = None


def acquire(message, source, speaker, provider):
    spans = list(clauses(message, source, speaker))
    model, fallback, failures = [], [], []
    for start in range(0, len(spans), 4):
        group = spans[start:start+4]
        try:
            found = provider.select("v5-acquire",
                "Select explicit durable facts about the speaker or documented events. Ignore suggestions, questions, filler and negated events. Preserve attribution. Select uncertain only for an actual tentative plan. Classify each selected id once.",
                {"speaker": speaker, "passages": [{"id": i, "text": s.text} for i,s in enumerate(group)]},
                len(group), categories=True)
            model.extend((group[i], kind) for i,kind in found.items())
        except ProviderError:
            failures.append(provider.reason)
            fallback.extend((s, kind) for s in group if (kind := classify(s)))
    return model, fallback, failures
