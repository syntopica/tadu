"""The documents a collection scans."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.glob_matches import glob_matches
from tadu.is_assessment_file import is_assessment_file
from tadu.list_checkout_files import list_checkout_files
from tadu.list_root_files import list_root_files
from tadu.split_scan_entry import split_scan_entry

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def scanned_documents(top: Path, collection: FactCollection) -> tuple[tuple[Path, Path], ...]:
    """`(base, name)` per file a `scan` entry matches and no `scan_exclude` entry of its base does.

    A plain glob lists what git lists under `top`, and `base` is `top`; a `<root>:<glob>` entry
    walks that evidence root, which is `base`. `name` is relative to `base`; an undeclared root
    matches nothing. An assessment is never a document: an opinion may quote what it doubts.
    """
    excludes = [split_scan_entry(g) for g in collection.scan_exclude]
    checkout: tuple[str, ...] | None = None
    found: dict[tuple[Path, Path], None] = {}
    for root, glob in (split_scan_entry(g) for g in collection.scan):
        if root is None:
            checkout = list_checkout_files(top) if checkout is None else checkout
            base, names = top, checkout
        elif root in collection.evidence_roots:
            base = collection.directory / collection.evidence_roots[root]
            names = list_root_files(base, glob)
        else:
            continue
        for name in names:
            if (
                glob_matches(name, glob)
                and not any(r == root and glob_matches(name, g) for r, g in excludes)
                and not is_assessment_file(base / name)
            ):
                # keys: two entries matching one file must read it once
                found[base, Path(name)] = None
    return tuple(found)
