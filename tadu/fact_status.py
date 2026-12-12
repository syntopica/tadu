"""The computed status of a fact; never stored."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_is_stale import fact_is_stale

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_index import FactIndex


def fact_status(index: FactIndex, fact_id: str, today: date) -> str:
    """Its state, or for a verified fact superseded, retracted, stale or current."""
    collection, fact = index.facts[fact_id]
    state = str(fact.get("state"))
    if state != "verified":
        return state
    if index.successors.get(fact_id):
        return "superseded"
    if fact.get("value") is None:
        return "retracted"
    return "stale" if fact_is_stale(collection, fact, today) else "current"
