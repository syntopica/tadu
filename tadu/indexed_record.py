"""Look up a fact, finding or check by its full id."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def indexed_record(
    index: RecordIndex, record_id: str
) -> tuple[FactCollection, dict[str, object]] | None:
    """Its collection and content; None when no collection holds it or it cannot be read."""
    for records in (index.facts.facts, index.findings, index.checks):
        if record_id in records:
            return records[record_id]
    return None
