"""Experimental retrieval of user-attributed quantity spans. No write or answer path."""
from dataclasses import dataclass, replace
import re
import sys

from trace_mem.event_quantities import PERSONAL, Quantity, pack, select_events


EXTRA = {
    "steps": r"\bI (?:managed|completed|accumulated|reached|racked up|ended (?:the day )?with|finished (?:the day )?with)\b|\bmy (?:watch|phone|fitness band) (?:shows?|showed|logged|recorded|counted)\b",
    "food": r"\bI (?:picked up|splurged on|treated myself to|shelled out|stopped for)\b|\bmy (?:bill|order|coffee|breakfast|lunch|dinner) (?:came to|was|cost)\b",
}
EXPANDED = {k: re.compile(f"(?:{p.pattern})|(?:{EXTRA[k]})", re.I) for k, p in PERSONAL.items()}
BOUNDARY = re.compile(r"(?<=[.!?])\s+|[;\n]+")
COORDINATE = re.compile(r"(?:,?\s+)(?:and|but|whereas|while)\s+(?=(?:I|he|she|they|we|my|his|her|their)\b)", re.I)
QUOTED = re.compile(r'''"[^"]*(?:"|$)|“[^”]*(?:”|$)|‘[^’]*(?:’|$)|(?<!\w)'[^']*(?:'(?!\w)|$)''')
NONLITERAL = re.compile(r"\b(?:said|says|told|wrote|quoted|pretend|imagine|example|fictional|hypothetically|suppose|would have|if)\b", re.I)


def spans(text):
    # Mask quotations before splitting, preserving offsets into the source turn.
    masked = QUOTED.sub(lambda m: " " * len(m.group()), text)
    begin = 0
    for end, following in [(m.start(), m.end()) for m in BOUNDARY.finditer(masked)] + [(len(text), len(text))]:
        sentence = masked[begin:end]
        if not NONLITERAL.search(sentence):
            offset = 0
            for limit, after in [(m.start(), m.end()) for m in COORDINATE.finditer(sentence)] + [(len(sentence), len(sentence))]:
                part = sentence[offset:limit]
                if part.strip():
                    yield begin + offset, begin + limit, part
                offset = after
        begin = following


@dataclass(frozen=True)
class SpanQuantity(Quantity):
    begin: int = 0
    end: int = 0

    def wire(self):
        return [*super().wire(), self.begin, self.end]


def select_spans(events, unit, start, end, *, expanded=False, limit=3000):
    """Reuse the existing event ledger, then restore real turn and character coordinates."""
    fragments, sources, observed = [], {}, {}
    for event in events:
        if event.role != "user" or event.observed_on > end:
            continue
        key = (event.session_id, event.turn)
        if key in observed:
            if observed[key] != event:
                raise ValueError("Conflicting versions of a source turn")
            continue
        observed[key] = event
        for begin, stop, part in spans(event.message):
            internal = len(fragments) + 1
            fragments.append(replace(event, turn=internal, message=part))
            sources[event.session_id, internal] = (event.turn, begin, stop)
    result = select_events(fragments, unit, start, end, limit=sys.maxsize,
                           personal_patterns=EXPANDED if expanded else PERSONAL)
    records = []
    for r in result["records"]:
        turn, begin, stop = sources[r.session, r.turn]
        prior = tuple((sid, *sources[sid, ref]) for sid, ref in r.previous)
        records.append(SpanQuantity(r.session, turn, r.day, r.amount, prior, begin, stop))
    return pack(records, limit)
