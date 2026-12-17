"""One record inside a brief."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.brief_json import brief_json
from tadu.brief_line import brief_line
from tadu.indexed_record import indexed_record
from tadu.record_kind_name import record_kind_name

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def brief_record(index: RecordIndex, record_id: str, state: str) -> str:
    """Its kind, id and state today, and all it says."""
    found = indexed_record(index, record_id)
    said = "(it cannot be read here)" if found is None else brief_json(found[1])
    return f"{record_kind_name(record_id)} {record_id}: {brief_line(state)}\n{said}"
