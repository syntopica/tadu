"""Whether a directory given on the command line asks for a collection's records."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def collection_in_scope(collection: FactCollection, directory: Path) -> bool:
    """True for every collection, unless `directory` is itself a collection: then only for that one."""
    if not (directory / FACT_MANIFEST).is_file():
        return True
    return collection.directory.samefile(directory)
