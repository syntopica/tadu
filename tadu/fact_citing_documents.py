"""Find the documents that cite a fact."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_document_path import checkout_document_path
from tadu.fact_document_size_cap import MAX_DOCUMENT_BYTES
from tadu.find_citations import find_citations
from tadu.resolve_fact_id import resolve_fact_id
from tadu.scanned_documents import scanned_documents

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_index import FactIndex


def fact_citing_documents(
    index: FactIndex, top: Path, fact_id: str
) -> tuple[tuple[Path, int], ...]:
    """`(path, line)` of each citation of `fact_id` in a file some collection scans.

    A file is scanned when a `scan` glob of a collection matches it and no `scan_exclude` of
    that collection does. The path is relative to `top`, or absolute for a file under an evidence
    root. Files over 2 MB, unreadable or not UTF-8 are
    skipped here, and so is a path that leaves its base through a symlink; doctor reports them. Allow markers are not citations.
    """
    scanned = {d for c in index.collections for d in scanned_documents(top, c)}
    found: set[tuple[Path, int]] = set()
    for base, name in scanned:
        shown = name if base == top else base / name
        try:
            path = checkout_document_path(base, name)
            if path is None or path.stat().st_size > MAX_DOCUMENT_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        found.update(
            (shown, line)
            for line, id_text, allow in find_citations(text)
            if not allow and resolve_fact_id(index, id_text) == fact_id
        )
    return tuple(sorted(found))
