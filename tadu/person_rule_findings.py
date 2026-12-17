"""The facts no person rule covers: K004."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_persons import fact_persons
from tadu.fact_status import fact_status
from tadu.finding import Finding

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex

_LIVE = ("current", "stale", "retracted", "claimed")


def person_rule_findings(
    collection: FactCollection, index: FactIndex, today: date
) -> tuple[Finding, ...]:
    """One per `<topic>/<subject>` of a live fact; none in a collection without person rules."""
    if not collection.person_rules:
        return ()
    missed = {
        f"{fact.get('topic')}/{fact.get('subject')}"
        for fact_id, (owner, fact) in index.facts.items()
        if owner is collection
        and fact_status(index, fact_id, today) in _LIVE
        and not fact_persons(collection, fact)
    }
    return tuple(
        Finding("K004", "warning", str(collection.manifest), 0, f"no person rule matches {about}")
        for about in sorted(missed)
    )
