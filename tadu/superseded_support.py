"""What replaced a superseded fact under a finding."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.current_successor import current_successor
from tadu.support import Support

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def superseded_support(index: FactIndex, fact_id: str) -> Support:
    """Superseded with its current successor, or retracted when that one holds no value."""
    successor = current_successor(index, fact_id)
    if successor is None:
        message = "superseded, by a chain that forks or returns"
        return Support(fact_id, "superseded", None, message)
    if index.facts[successor][1].get("value") is None:
        return Support(fact_id, "retracted", successor, f"retracted by {successor}")
    return Support(fact_id, "superseded", successor, f"superseded by {successor}")
