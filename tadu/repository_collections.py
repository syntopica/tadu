"""Every fact collection of a checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.find_fact_manifests import find_fact_manifests
from tadu.load_fact_collections import load_fact_collections

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def repository_collections(top: Path) -> tuple[tuple[FactCollection, ...], tuple[str, ...]]:
    """The collections under `top`, by manifest path, and one warning per manifest skipped."""
    return load_fact_collections(find_fact_manifests(top))
