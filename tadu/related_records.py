"""The other records about the same matter as one record."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.indexed_record import indexed_record
from tadu.record_status import record_status
from tadu.rested_on import rested_on

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex

_REPLACED = ("superseded", "refuted", "dropped", "corrected")


def related_records(index: RecordIndex, record_id: str, today: date) -> tuple[str, ...]:
    """Ids in its collection with its subject, then those with only its topic, each part by id.

    Without the record, what it rests on, and what was closed or replaced.
    """
    found = indexed_record(index, record_id)
    if found is None:
        return ()
    collection, record = found
    known = {record_id, *rested_on(record)}
    same: dict[str, list[str]] = {"subject": [], "topic": []}
    for one, (held, other) in sorted(
        {**index.facts.facts, **index.findings, **index.checks}.items()
    ):
        if held.directory != collection.directory or one in known:
            continue
        shared = next((k for k in same if other.get(k) == record.get(k)), None)
        if shared and record_status(index, one, today) not in _REPLACED:
            same[shared].append(one)
    return (*same["subject"], *same["topic"])
