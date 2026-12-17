"""Put a record together with the opinions about it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessed_record import AssessedRecord
from tadu.assessment_group import assessment_group
from tadu.record_fingerprint import record_fingerprint
from tadu.record_status import record_status
from tadu.view_assessment import view_assessment

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def assess_record(
    index: RecordIndex,
    found: tuple[FactCollection, dict[str, object]],
    opinions: list[dict[str, object]],
    today: date,
) -> AssessedRecord:
    """The record `found` in `index`, with `opinions` compared with what it says now."""
    record_id = str(found[1]["id"])
    # without an opinion there is nothing to compare
    fingerprint = record_fingerprint(index, record_id) if opinions else None
    views = tuple(view_assessment(index, one, fingerprint) for one in opinions)
    status = record_status(index, record_id, today)
    return AssessedRecord(record_id, *found, status, views, assessment_group(status, views))
