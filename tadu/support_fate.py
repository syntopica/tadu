"""What became of a fact or check under a finding, as far as an opinion is concerned."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.fact_status import fact_status
from tadu.stored_record_paths import stored_record_paths

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex

_FATES = ("superseded", "retracted", "refuted", "dropped")


def support_fate(index: RecordIndex, record_id: str) -> str | None:
    """The fact's status when it no longer stands, `unknown` when nothing holds the id, else None."""
    if record_id in index.facts.facts:
        # the day only tells a stale fact, which still stands
        status = fact_status(index.facts, record_id, date.min)
        return status if status in _FATES else None
    held = record_id in index.checks or any(
        stored_record_paths(c, record_id) for c in index.facts.collections
    )
    return None if held else "unknown"
