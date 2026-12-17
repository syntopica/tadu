"""What doctor says about the record an assessment judges."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.collection_holds import collection_holds
from tadu.finding import Finding

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def assessment_target_findings(
    path: Path, assessment: dict[str, object], collection: FactCollection, index: RecordIndex
) -> tuple[Finding, ...]:
    """A001 when its collection does not hold the record. Opinions are work to do, not damage."""
    target = str(assessment["of"])
    if collection_holds(index, collection, target):
        return ()
    message = f"judges {target}, which this collection does not hold"
    return (Finding("A001", "error", str(path), 0, message),)
