"""The files that hold a fact, finding or check."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.record_kinds import RECORD_KINDS

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def stored_record_paths(collection: FactCollection, record_id: str) -> tuple[Path, ...]:
    """Those named after the id in `collection`, readable or not; a fact being closed has two."""
    # keys: one folder per kind, by the prefix of its ids
    folders: dict[str, tuple[str, ...]] = {
        kind.prefix: (kind.folder,) for kind in RECORD_KINDS.values()
    }
    folders["f-"] = (FACT_OPEN, FACT_CLOSED)
    paths = (
        collection.directory / folder / f"{record_id}.json"
        for folder in folders.get(record_id[:2], ())
    )
    return tuple(p for p in paths if p.is_file())
