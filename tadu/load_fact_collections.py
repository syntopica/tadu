"""Load the fact collections of a list of manifests."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_collection_error import FactCollectionError
from tadu.load_fact_collection import load_fact_collection
from tadu.newer_format_error import NewerFormatError

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def load_fact_collections(
    manifests: tuple[Path, ...],
) -> tuple[tuple[FactCollection, ...], tuple[str, ...]]:
    """The collections, in the order of their manifests, and one warning per manifest skipped.

    A manifest that does not load is skipped, so one bad manifest hides no other.
    """
    found, warnings = [], []
    for manifest in manifests:
        try:
            found.append(load_fact_collection(manifest))
        except (FactCollectionError, NewerFormatError) as error:
            warnings.append(f"tadu fact: warning: skipped {manifest}: {error}")
    return tuple(found), tuple(warnings)
