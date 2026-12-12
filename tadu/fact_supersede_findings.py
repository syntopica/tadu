"""The findings of one fact's `supersedes` link: V011."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_supersede_cycle import fact_supersede_cycle
from tadu.finding import Finding
from tadu.supersede_target_problem import supersede_target_problem

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex


def fact_supersede_findings(
    path: Path, data: dict[str, object], collection: FactCollection, index: FactIndex
) -> tuple[Finding, ...]:
    """V011 for a target that is missing, elsewhere or of another subject, a fork and a cycle."""
    target = data.get("supersedes")
    if not isinstance(target, str):
        return ()
    problems = [p] if (p := supersede_target_problem(data, target, collection, index)) else []
    if data.get("state") == "verified":
        rivals = index.successors.get(target, ())
        if len(rivals) > 1:
            problems.append(f"{len(rivals)} verified facts supersede {target}: a fork")
        if fact_supersede_cycle(index, str(data.get("id"))):
            problems.append("supersedes chain returns to this fact: a cycle")
    return tuple(Finding("V011", "error", str(path), 0, p) for p in problems)
