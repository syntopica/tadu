"""Find the fact collection a command works on."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.fact_checkout import fact_checkout
from tadu.fact_layout import FACT_MANIFEST
from tadu.fact_usage_error import FactUsageError
from tadu.load_fact_collection import load_fact_collection

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def fact_scope(directory: str) -> FactCollection:
    """The collection in `directory`; FactUsageError outside git or without a manifest.

    FactCollectionError for a damaged manifest, NewerFormatError for one from a newer tadu.
    """
    path = Path(directory)
    fact_checkout(path)
    manifest = path / FACT_MANIFEST
    if not manifest.is_file():
        msg = f"{manifest} not found: run tadu fact init --dir {directory} --write"
        raise FactUsageError(msg)
    return load_fact_collection(manifest)
