"""Every fact collection of a checkout."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.fact_collection_error import FactCollectionError
from tadu.find_fact_manifests import find_fact_manifests
from tadu.load_fact_collection import load_fact_collection
from tadu.newer_format_error import NewerFormatError

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def repository_collections(top: Path) -> tuple[FactCollection, ...]:
    """The collections under `top`, by manifest path; a manifest that does not load is skipped.

    Each skipped manifest costs one warning line on stderr, so one bad manifest hides no other.
    """
    found = []
    for manifest in find_fact_manifests(top):
        try:
            found.append(load_fact_collection(manifest))
        except (FactCollectionError, NewerFormatError) as error:
            print(f"tadu fact: warning: skipped {manifest}: {error}", file=sys.stderr)
    return tuple(found)
