"""Check the keys every kind of record has in common."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_fact_date import is_fact_date
from tadu.is_filled_text import is_filled_text
from tadu.is_one_line import is_one_line
from tadu.label_pattern import LABEL_PATTERN
from tadu.record_id_is import record_id_is

if TYPE_CHECKING:
    from tadu.record_kind import RecordKind


def record_shape_problems(record: dict[str, object], kind: RecordKind) -> tuple[str, ...]:
    """Problems of type, form and missing keys, each starting with its key."""
    out = [f"{k}: required" for k in kind.required if k not in record]
    version = record.get("tadu")
    if "tadu" in record and (type(version) is not int or str(version) != "2"):
        out.append("tadu: must be the integer 2")
    if "record" in record and record["record"] != kind.name:
        out.append(f"record: must be {kind.name}")
    if "id" in record and not record_id_is(record["id"], kind.prefix):
        out.append(f"id: must be {kind.prefix} and a lowercase UUID4")
    subject = record.get("subject")
    if "subject" in record and not (isinstance(subject, str) and LABEL_PATTERN.fullmatch(subject)):
        out.append("subject: must be a slug: lowercase letters, digits and hyphens")
    for key in (k for k in kind.lists if k in record):
        items = record[key]
        if not isinstance(items, list) or not all(
            is_filled_text(t) and is_one_line(t) for t in items
        ):
            out.append(f"{key}: must be a list of non-blank lines")
        elif not items and key in kind.filled:
            out.append(f"{key}: must not be empty")
    out += [
        f"{k}: must be one non-blank line"
        for k in kind.lines
        if k in record and not (is_filled_text(record[k]) and is_one_line(str(record[k])))
    ]
    out += [
        f"{k}: must be a real day YYYY-MM-DD"
        for k in kind.dates
        if k in record and not is_fact_date(record[k])
    ]
    out += [
        f"{k}: must be one of {', '.join(allowed)}"
        for k, allowed in kind.choices.items()
        if k in record and record[k] not in allowed
    ]
    return tuple(out)
