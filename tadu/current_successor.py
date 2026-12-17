"""The fact that stands in a superseded one's place."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def current_successor(index: FactIndex, fact_id: str) -> str | None:
    """The end of the `supersedes` chain from `fact_id`; None when it forks or returns."""
    passed = {fact_id}
    while after := index.successors.get(fact_id):
        fact_id = after[0]
        if len(after) > 1 or fact_id in passed:
            return None
        passed.add(fact_id)
    return fact_id
