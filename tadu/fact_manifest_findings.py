"""The findings of a checkout's fact manifests: K001 and K002."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.collection_placement_problems import collection_placement_problems
from tadu.fact_collection_error import FactCollectionError
from tadu.finding import Finding
from tadu.load_fact_collection import load_fact_collection
from tadu.newer_format_error import NewerFormatError

if TYPE_CHECKING:
    from pathlib import Path


def fact_manifest_findings(top: Path, manifests: tuple[Path, ...]) -> tuple[Finding, ...]:
    """K001 for each manifest that does not load, K002 for each misplaced collection."""
    found: list[Finding] = []
    for manifest in manifests:
        try:
            load_fact_collection(manifest)
        except FactCollectionError as error:
            found += [Finding("K001", "error", str(manifest), 0, p) for p in error.problems]
        except NewerFormatError as error:
            found.append(Finding("K001", "error", str(manifest), 0, str(error)))
    found += [
        Finding("K002", "error", str(manifest), 0, f"collection {problem}")
        for manifest, problem in collection_placement_problems(top, manifests)
    ]
    return tuple(found)
