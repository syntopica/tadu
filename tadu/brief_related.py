"""The part of a brief that names the other records about the same matter."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.brief_line import brief_line
from tadu.indexed_record import indexed_record
from tadu.record_kind_name import record_kind_name
from tadu.related_records import related_records

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex

_SHOWN = 30


def brief_related(index: RecordIndex, record_id: str, today: date) -> str:
    """One line per record: kind, id, topic, subject and the title of a fact, never what it says."""
    ids = related_records(index, record_id, today)
    lines = ["Others on the same subject or topic, not part of this record:"]
    for one in ids[:_SHOWN]:
        found = indexed_record(index, one)
        record = found[1] if found else {}
        about = f"{record.get('topic')}/{record.get('subject')}"
        title = f": {record['title']}" if "title" in record else ""
        lines.append(f"- {record_kind_name(one)} {one} {brief_line(about + title)}")
    if len(ids) > _SHOWN:
        lines.append(f"- and {len(ids) - _SHOWN} more")
    return "\n".join(lines if ids else (*lines, "(none)"))
