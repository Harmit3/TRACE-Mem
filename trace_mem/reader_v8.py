"""Narrow, typed answers over authorized dated records. Unsupported questions are explicit."""
from dataclasses import dataclass
from decimal import Decimal
import re

PLACE = r"[A-Z][a-zA-Z'-]*(?: [A-Z][a-zA-Z'-]*){0,3}"
LOCATION = {
    "residence": re.compile(r"(?:I (?:now )?live in|My home is in|I moved to) (" + PLACE + r")[.!]?"),
    "visit": re.compile(r"I (?:am visiting|temporarily visited) (" + PLACE + r")(?: for (?:one day|a conference))?[.!]?"),
}
MONEY = re.compile(r"I (paid|spent|received a refund of) ([$€£])([0-9]{1,12}(?:\.[0-9]{1,2})?) (?:for|on) ([\w -]{1,60})[.]?", re.I)
PROPOSAL = re.compile(r"(?:We|I) considered (.+?) but (?:did not approve (?:it|the change)|declined the switch)[.]?", re.I)


@dataclass(frozen=True)
class Decision:
    route: str
    status: str
    text: str | None = None
    sources: tuple = ()


def route(question):
    q = question.casefold().strip(" ?.!")
    if re.fullmatch(r"(?:where (?:do i live(?: now)?|did i live|is my home|was my home)|what (?:is|was) my residence)(?: (?:at the selected date|on \d{4}-\d{2}-\d{2}|now))?", q):
        return "residence"
    if re.fullmatch(r"where (?:am i visiting|did i temporarily visit)(?: on the selected date)?", q):
        return "visit"
    if re.fullmatch(r"(?:how much did i (?:spend|pay)(?: altogether)?|what was my total spending)(?: on [\w -]+)?", q):
        return "money"
    if re.fullmatch(r"did (?:we|i) approve [\w -]+", q):
        return "proposal"
    return "open"


def decide(question, as_of, evidence, authorized, *, exhaustive=False):
    """authorized(id) resolves the current permitted version or returns None.

    exhaustive is trusted caller metadata for a complete authorized scope. Totals
    describe only that scope. Retrieved packets always leave it false.
    """
    kind = route(question)
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", question)
    if dates and dates != [as_of.isoformat()]:
        return Decision(kind, "date mismatch")
    seen = {}
    for fact in evidence:
        if authorized(fact.fact_id) != fact or fact.source.observed_on > as_of or not fact.visible_on(as_of):
            return Decision(kind, "ineligible")
        seen[fact.fact_id] = fact
    if kind == "open":
        return Decision(kind, "unsupported")
    values = []
    observations = set()
    terms = re.split(r"\s+and\s+", question.lower().partition(" on ")[2].strip(" ?."))
    for f in seen.values():
        value = f.value.strip()
        observation = (f.source.reference, value, f.valid_from, f.valid_to)
        if observation in observations:
            continue
        observations.add(observation)
        if kind in LOCATION:
            m = LOCATION[kind].fullmatch(value)
            if m:
                values.append((m[1], f.fact_id))
            elif re.search(r"\b(?:live|residence|moved|home)\b" if kind == "residence" else r"\bvisiting\b", value, re.I):
                return Decision(kind, "unresolved statement")
        elif kind == "proposal":
            m = PROPOSAL.fullmatch(value)
            subject = re.split(r"\bapprove ", question.casefold(), maxsplit=1)[-1].strip(" ?.")
            if m and subject == m[1].casefold():
                values.append(("No", f.fact_id))
            elif subject in value.casefold():
                return Decision(kind, "unresolved statement")
        else:
            m = MONEY.fullmatch(value)
            if not m:
                if re.search(r"[$€£]|\b(?:refund|expense|paid|spent|correction|purchased|bought|cost|charged|dollars?|euros?|pounds?|USD|EUR|GBP)\b", value, re.I):
                    return Decision(kind, "unresolved transaction")
                continue
            if any(terms) and not any(re.search(r"\b"+re.escape(t)+r"\b", m[4], re.I) for t in terms):
                continue
            amount = Decimal(m[3]) * (-1 if "refund" in m[1].lower() else 1)
            values.append(((m[2], amount), f.fact_id))
    refs = tuple(ref for _, ref in values)
    if not values:
        return Decision(kind, "no support")
    if kind == "money":
        units = {v[0] for v, _ in values}
        if len(units) != 1:
            return Decision(kind, "mixed currencies")
        total = sum(v[1] for v, _ in values)
        value = f"{units.pop()}{total:.2f}"
        return Decision(kind, "total" if exhaustive else "subtotal", value if exhaustive else "Evidence-limited subtotal: "+value, refs)
    unique = {v for v, _ in values}
    return Decision(kind, "lookup", unique.pop(), refs) if len(unique)==1 else Decision(kind, "conflict")


def hybrid(question, as_of, evidence, authorized, fallback, *, exhaustive=False):
    """The caller supplies a frozen reader only for isolated, permitted inference."""
    evidence = tuple(evidence)
    result = decide(question, as_of, evidence, authorized, exhaustive=exhaustive)
    if result.status != "unsupported":
        return result
    generated = fallback(question, evidence, as_of)
    allowed = {f.fact_id for f in evidence}
    if any(authorized(f.fact_id) != f for f in evidence):
        return Decision("open", "ineligible")
    if set(generated.citations) - allowed:
        return Decision("open", "invalid citation")
    return Decision("open", "fallback", generated.text, tuple(generated.citations))


def reviewed_fact(version_id, source, passage):
    """Build a fact from a reviewed passage and trusted source envelope.

    Caller owns identity, observation time, grants and replacement choice. An
    explicit effective date changes neither observation time nor permissions.
    """
    from datetime import date
    from .memory import Fact
    match = re.fullmatch(r"Effective (\d{4}-\d{2}-\d{2}), (.+)", passage)
    effective = date.fromisoformat(match[1]) if match else source.observed_on
    value = match[2] if match else passage
    if not version_id or not source.reference or not 0 < len(value) <= 500:
        raise ValueError("Invalid reviewed source")
    return Fact(version_id, "owner", "reviewed passage", value, source, effective)
