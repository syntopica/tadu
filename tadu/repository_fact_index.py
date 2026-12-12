"""The index of every fact of a checkout, for a read-only command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.print_fact_warnings import print_fact_warnings
from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_index import FactIndex


def repository_fact_index(top: Path) -> FactIndex:
    """Index the collections under `top`, printing a warning for each manifest skipped."""
    collections, warnings = repository_collections(top)
    print_fact_warnings(warnings)
    return build_fact_index(collections)
