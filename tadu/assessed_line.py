"""The heading of a record in the list of what needs another look."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.assessed_record import AssessedRecord


def assessed_line(record: AssessedRecord) -> str:
    """Group, the start of the id, topic/subject, status, and what the record is about."""
    data = record.data
    statement = data.get("statement")
    about = data.get("question") or data.get("title")
    if not about and isinstance(statement, list):
        about = statement[0]
    where = f"{data.get('topic')}/{data.get('subject')}"
    return f"{record.group or 'not listed'} {record.id[:10]} {where} {record.status}: {about}"
