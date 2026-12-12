"""Whether a verified fact is past its review date."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from tadu.is_fact_date import is_fact_date

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def fact_is_stale(collection: FactCollection, fact: dict[str, object], today: date) -> bool:
    """`review_after`, else `as_of` plus the predicate's days; no limit or unknown predicate is never stale."""
    review = fact.get("review_after")
    if is_fact_date(review):
        return today > date.fromisoformat(str(review))
    predicate = collection.predicates.get(str(fact.get("predicate")))
    as_of = fact.get("as_of")
    if predicate is None or predicate.stale_after_days is None or not is_fact_date(as_of):
        return False
    return today > date.fromisoformat(str(as_of)) + timedelta(days=predicate.stale_after_days)
