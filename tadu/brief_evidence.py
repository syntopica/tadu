"""The numbered evidence of a brief."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.brief_json import brief_json
from tadu.brief_line import brief_line
from tadu.evidence_sources import evidence_sources
from tadu.evidence_state import evidence_state
from tadu.indexed_record import indexed_record

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def brief_evidence(index: RecordIndex, record_ids: tuple[str, ...]) -> tuple[str, ...]:
    """`E1`, `E2` and so on: path, page, collection, what it is here and which record names it."""
    lines = []
    for record_id in record_ids:
        found = indexed_record(index, record_id)
        if found is None:
            continue
        collection, record = found
        for source in evidence_sources(record):
            root = f"{source['root']}:" if source.get("root") else ""
            page = f", page {brief_line(source['page'])}" if source.get("page") else ""
            # as JSON, so that a path cannot add a line to the brief
            path = brief_json(f"{root}{source['path']}")
            state = evidence_state(collection, source)
            lines.append(
                f"{path}{page}: {state} (named by {record_id}, in {collection.directory.name})"
            )
    # keys: one line per file, page and record that names it
    return tuple(f"E{number} {line}" for number, line in enumerate(dict.fromkeys(lines), 1))
