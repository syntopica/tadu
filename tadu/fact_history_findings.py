"""History findings of one collection: V007, V016 and K003."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.git_checkout import git_checkout
from tadu.history_error import HistoryError
from tadu.history_offenders import history_offenders
from tadu.predicate_type_findings import predicate_type_findings
from tadu.verified_history import verified_history

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_history_findings(
    top: Path, collection: FactCollection, working: dict[str, dict[str, object]]
) -> tuple[Finding, ...]:
    """V007 per committed verified fact that changed, K003 per retyped predicate, or one V016.

    `working` maps each readable fact's id to its record. Shallow or absent history gives V016
    and nothing else.
    """
    path = str(collection.manifest)
    try:
        shallow = git_checkout(top)[1]
        history = (
            None
            if shallow
            else verified_history(top, collection.directory.relative_to(top).as_posix())
        )
    except HistoryError:
        history = None
    if history is None:
        message = "git history is shallow or absent: the history check was skipped"
        return (Finding("V016", "warning", path, 0, message),)
    first, later = history
    found = [
        Finding("V007", "error", path, 0, f"verified fact {fact_id} changed at {where}")
        for fact_id, where in history_offenders(first, later, working).items()
    ]
    return (*found, *predicate_type_findings(top, collection, first))
