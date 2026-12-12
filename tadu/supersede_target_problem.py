"""What is wrong with the fact a fact supersedes."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex


def supersede_target_problem(
    data: dict[str, object], target: str, collection: FactCollection, index: FactIndex
) -> str | None:
    """The first defect of the target: missing, in another collection, unverified, or another subject."""
    hit = index.facts.get(target)
    other, old = hit if hit is not None else (collection, {})
    problems = {
        "which does not exist": hit is None,
        "which is in another collection": other.directory != collection.directory,
        "which is not a verified fact": old.get("state") != "verified",
        "which has another subject or predicate": (old.get("subject"), old.get("predicate"))
        != (data.get("subject"), data.get("predicate")),
    }
    reason = next((why for why, bad in problems.items() if bad), None)
    return None if reason is None else f"supersedes {target}, {reason}"
