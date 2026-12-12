"""The documents a collection scans."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.glob_matches import glob_matches
from tadu.list_checkout_files import list_checkout_files

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def scanned_documents(top: Path, collection: FactCollection) -> tuple[Path, ...]:
    """Paths under `top` that git lists and a `scan` glob matches, less the `scan_exclude` ones."""
    return tuple(
        Path(name)
        for name in list_checkout_files(top)
        if any(glob_matches(name, g) for g in collection.scan)
        and not any(glob_matches(name, g) for g in collection.scan_exclude)
    )
