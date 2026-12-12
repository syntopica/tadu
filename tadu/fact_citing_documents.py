"""Find the documents that cite a fact."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.find_citations import find_citations
from tadu.glob_matches import glob_matches
from tadu.list_checkout_files import list_checkout_files
from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex

_MAX_BYTES = 2 * 1024 * 1024


def fact_citing_documents(
    index: FactIndex, top: Path, fact_id: str
) -> tuple[tuple[Path, int], ...]:
    """`(path under top, line)` of each citation of `fact_id` in a file some collection scans.

    A file is scanned when a `scan` glob of a collection matches it and no `scan_exclude` of
    that collection does (globs read from `top`). Files over 2 MB, unreadable or not UTF-8 are
    skipped here, and so is a path that leaves `top` through a symlink; doctor reports them. Allow markers are not citations.
    """
    names = list_checkout_files(top)
    scanned = {
        n
        for c in index.collections
        for n in names
        if any(glob_matches(n, g) for g in c.scan)
        and not any(glob_matches(n, g) for g in c.scan_exclude)
    }
    found: set[tuple[Path, int]] = set()
    for name in scanned:
        path = top / name
        try:
            if not path.resolve().is_relative_to(top.resolve()):
                continue
            if not path.is_file() or path.stat().st_size > _MAX_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        found.update(
            (Path(name), line)
            for line, id_text, allow in find_citations(text)
            if not allow and resolve_fact_id(index, id_text) == fact_id
        )
    return tuple(sorted(found))
