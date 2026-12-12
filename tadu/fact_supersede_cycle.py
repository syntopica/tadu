"""Whether a fact's chain of verified `supersedes` links comes back to it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def fact_supersede_cycle(index: FactIndex, fact_id: str) -> bool:
    """True when following `supersedes` through verified facts returns to `fact_id`."""
    seen, current = {fact_id}, fact_id
    while True:
        hit = index.facts.get(current)
        if hit is None or hit[1].get("state") != "verified":
            return False
        current = str(hit[1].get("supersedes"))
        if current == fact_id:
            return True
        if current in seen:
            return False
        seen.add(current)
