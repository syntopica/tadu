"""A record of the list as JSON."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.record_kind_name import record_kind_name

if TYPE_CHECKING:
    from tadu.assessed_record import AssessedRecord


def assessed_json(record: AssessedRecord) -> dict[str, object]:
    """What names the record, its group, and each stored opinion plus `current` and `state`."""
    data = record.data
    return {
        "id": record.id,
        "record": record_kind_name(record.id),
        "topic": data.get("topic"),
        "subject": data.get("subject"),
        "status": record.status,
        "group": record.group,
        "assessments": [{**v.data, "current": v.current, "state": v.state} for v in record.views],
    }
