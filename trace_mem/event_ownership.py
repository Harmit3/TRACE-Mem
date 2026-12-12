"""Read-only candidate enumeration for an ownership/status classifier.

No benchmark annotations, model calls, or certified totals are used here.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from trace_mem.event_quantities import UNITS


@dataclass(frozen=True)
class LiteralCandidate:
    session: int
    turn: int
    observed_on: date
    begin: int
    end: int
    amount: Decimal
    message: str
    prior_user_messages: tuple[str, ...]


def literal_candidates(events, unit, start, end, *, context_turns=2):
    """Enumerate observed user literals, with strictly earlier user context.

    The window refers to observation dates, not inferred event dates.
    Candidate enumeration does not establish ownership or actuality.
    """
    if unit not in UNITS or start > end or context_turns < 0:
        raise ValueError("Invalid candidate configuration")
    seen = {}
    for event in events:
        if event.role != "user" or event.observed_on > end:
            continue
        key = (event.session_id, event.turn)
        if key in seen and seen[key] != event:
            raise ValueError("Conflicting versions of a source turn")
        seen[key] = event
    history = []
    for event in sorted(seen.values(),
                        key=lambda e: (e.observed_on, e.session_id, e.turn)):
        if event.observed_on >= start:
            context = tuple(history[-context_turns:]) if context_turns else ()
            for match in UNITS[unit].finditer(event.message):
                yield LiteralCandidate(
                    event.session_id, event.turn, event.observed_on,
                    match.start(), match.end(),
                    Decimal(match.group(1).replace(",", "")),
                    event.message, context,
                )
        history.append(event.message)
