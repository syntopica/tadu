"""What doctor says about the finding another one corrects."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def correction_findings(
    path: Path, finding: dict[str, object], collection: FactCollection, index: RecordIndex
) -> tuple[Finding, ...]:
    """N004 when `corrects` names nothing, another collection's finding, a fork or a cycle."""
    if "corrects" not in finding:
        return ()
    target = str(finding["corrects"])
    problems = []
    owner = index.findings.get(target)
    if owner is None or owner[0].directory != collection.directory:
        problems.append("which this collection does not hold")
    if len(index.corrected.get(target, ())) > 1:
        problems.append("which another finding corrects too")
    passed, step = {str(finding["id"])}, target
    while step in index.findings and step not in passed:
        passed.add(step)
        step = str(index.findings[step][1].get("corrects"))
    if step in passed:
        problems.append("in a chain that returns to itself")
    return tuple(
        Finding("N004", "error", str(path), 0, f"corrects {target}, {p}") for p in problems
    )
