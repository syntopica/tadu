"""Find the files and folders a check names as evidence."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.resolve_evidence_path import resolve_evidence_path
from tadu.split_scan_entry import split_scan_entry

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def evidence_entry_problems(
    collection: FactCollection, record: dict[str, object]
) -> tuple[tuple[str, str], ...]:
    """`(V009 or V020, message)` per `<root>:<path>` entry that is missing or leaves its root."""
    entries = record.get("evidence")
    out = []
    for number, entry in enumerate(entries if isinstance(entries, list) else ()):
        root, path = split_scan_entry(str(entry))
        try:
            resolve_evidence_path(collection, {"root": root, "path": path}, folders=True)
        except EvidenceError as error:
            out.append((error.code, f"evidence[{number}]: {error.message}"))
    return tuple(out)
