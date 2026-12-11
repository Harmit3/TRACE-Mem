"""Experimental exact sums over source-attributed, single-user event records."""
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, localcontext
import json
import re


NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
UNITS = {
    "food": re.compile(r"(?<![-\w])\$\s*(" + NUMBER + r"(?:\.\d{1,2})?)(?!\w|[.,]\d)"),
    "steps": re.compile(r"(?<![\w.,-])(" + NUMBER + r")\s+steps\b", re.I),
}
FOOD = re.compile(r"\b(food|meal|coffee|tea|breakfast|lunch|dinner|snacks?|groceries|pizza|sandwich|restaurant|takeout)\b", re.I)
PERSONAL = {
    "food": re.compile(r"\bI (?:just |also )?(?:spent|paid|bought|ordered|grabbed|purchased|had)\b|\bmy (?:lunch|dinner|breakfast|meal) cost\b", re.I),
    "steps": re.compile(r"\bI (?:just |also )?(?:walked|logged|took|did|hit|got|recorded|clocked)\b|\bmy (?:total|tracker|pedometer|step count)\b", re.I),
}
NONACTUAL = re.compile(r"\b(if|might|would|could|maybe|goal|target|plan(?:ned)?|budget|estimate|about|roughly|didn.t|not|never|tomorrow|refund(?:ed)?)\b", re.I)
REFERENCE = re.compile(r"\b(?:receipt|entry)\s+#([\w-]{1,40})(?![\w-])", re.I)
CORRECTION = re.compile(r"\b(?:correction|corrected|actually|instead)\b", re.I)
DAY = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


@dataclass(frozen=True)
class Quantity:
    session: int
    turn: int
    day: date
    amount: Decimal
    # Prior source turns for the same explicitly identified event.
    previous: tuple = ()

    def wire(self):
        return [self.session, self.turn, self.day.isoformat(), str(self.amount), list(self.previous)]


def pack(records, limit=3000):
    selected = []
    size = 2
    truncated = False
    for item in records:
        cost = len(json.dumps(item.wire(), separators=(",", ":")).encode()) + int(bool(selected))
        if size + cost > limit:
            truncated = True
            continue
        size += cost
        selected.append(item)
    return selected, size, truncated


def values(text, unit):
    return [Decimal(x.replace(",", "")) for x in UNITS[unit].findall(text)]


def exact_sum(amounts):
    items = tuple(amounts)
    if not items:
        return Decimal(0)
    # Preserve cents even if a supplied whole-dollar amount exceeds the
    # default Decimal context. Allow extra digits for carries across records.
    integer_digits = max(1, max(n.adjusted() + 1 for n in items))
    decimals = max(0, max(-n.as_tuple().exponent for n in items))
    with localcontext() as context:
        context.prec = integer_digits + decimals + len(str(len(items)))
        return sum(items, Decimal(0))


def select_events(events, unit, start, end, *, expected_sources=None, limit=3000, personal_patterns=PERSONAL):
    """Inventory is an external attestation of all relevant source turns for this query."""
    if unit not in UNITS or start > end or limit < 2:
        raise ValueError("Invalid unit, date window or packet limit")
    active, seen, signatures = {}, {}, {}
    issues = set()
    for e in sorted(events, key=lambda t: (t.observed_on, t.session_id, t.turn)):
        if e.role != "user" or e.observed_on > end:
            continue
        source = (e.session_id, e.turn)
        if source in seen:
            if seen[source] != (e.observed_on, e.message):
                issues.add("conflicting source versions")
            continue
        seen[source] = (e.observed_on, e.message)
        text = e.message.strip()
        amounts = values(text, unit)
        if not amounts:
            continue
        keys = REFERENCE.findall(text)
        key = keys[0].casefold() if len(keys) == 1 else None
        fixing = bool(CORRECTION.search(text))
        old = active.get(key)
        if not fixing and unit == "food" and not FOOD.search(text):
            continue
        if not fixing and not personal_patterns[unit].search(text):
            continue
        dates = DAY.findall(text)
        try:
            day = date.fromisoformat(dates[0]) if dates else e.observed_on
        except ValueError:
            issues.add("invalid event date")
            continue
        if not dates:
            if re.search(r"\byesterday\b", text, re.I):
                day -= timedelta(days=1)
            elif fixing and old:
                day = old.day
        if day > e.observed_on:
            continue
        if NONACTUAL.search(text) or "?" in text:
            if fixing and old:
                issues.add("uncertain correction")
            continue
        if len(amounts) != 1 or len(keys) > 1 or len(dates) > 1:
            issues.add("ambiguous numeric record")
            continue
        if fixing and not old:
            issues.add("unresolved correction")
            continue
        item = Quantity(*source, day, amounts[0])
        if old and fixing:
            item = Quantity(*source, day, amounts[0], (*old.previous, (old.session, old.turn)))
        elif old:
            if (old.day, old.amount) != (item.day, item.amount):
                issues.add("conflicting event identifier")
            continue
        elif not key:
            signature = (day, " ".join(text.casefold().split()))
            if signature in signatures:
                issues.add("possible duplicate without identifier")
                continue
            signatures[signature] = source
        active[key or source] = item
    in_window = [item for item in active.values() if start <= item.day <= end]
    selected, size, truncated = pack(sorted(in_window, key=lambda r: (r.day, r.session, r.turn)), limit)
    if truncated:
        issues.add("packet limit")
    represented = {ref for item in selected for ref in ((item.session, item.turn), *item.previous)}
    if expected_sources is None:
        issues.add("unverified source inventory")
    elif set(expected_sources) != represented:
        issues.add("source inventory mismatch")
    subtotal = exact_sum(r.amount for r in selected)
    return dict(records=selected, bytes=size, subtotal=subtotal, total=None if issues else subtotal,
                reasons=sorted(issues))
