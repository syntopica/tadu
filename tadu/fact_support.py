"""What happened to a fact since a finding last looked at it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_is_stale import fact_is_stale
from tadu.fact_status import fact_status
from tadu.seen_digest import seen_digest
from tadu.superseded_support import superseded_support
from tadu.support import Support

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_index import FactIndex


def fact_support(index: FactIndex, fact_id: str, seen: object, today: date) -> Support:
    """Superseded, retracted, refuted, dropped, edited, stale or unchanged, in that order.

    A claimed fact can be edited in place and can grow old, which its own status does not show.
    """
    collection, fact = index.facts[fact_id]
    status = fact_status(index, fact_id, today)
    if status == "superseded":
        return superseded_support(index, fact_id)
    state, message = "unchanged", "unchanged"
    if status in ("refuted", "dropped"):
        state, message = status, f"{status}: {fact.get('resolution')}"
    elif seen != seen_digest(fact):
        state, message = "edited", "edited since the last review"
    elif status != "retracted" and fact_is_stale(collection, fact, today):
        state, message = "stale", f"past its review date (as of {fact.get('as_of')})"
    return Support(fact_id, state, None, message)
