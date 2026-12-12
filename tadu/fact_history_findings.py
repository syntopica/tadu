"""History findings of one collection: V007, V016 and K003."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.history_error import HistoryError
from tadu.history_offenders import history_offenders
from tadu.history_unavailable import history_unavailable
from tadu.predicate_type_findings import predicate_type_findings
from tadu.verified_history import verified_history

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_history_findings(
    top: Path,
    collection: FactCollection,
    working: dict[str, dict[str, object]],
    unchecked: frozenset[str] = frozenset(),
) -> tuple[Finding, ...]:
    """V007 per committed verified fact that changed, K003 per retyped predicate, or one V016.

    `working` maps each checkable fact's id to its record; `unchecked` holds ids of working files
    this tadu cannot compare (a newer version, V002), which are never read as changed or missing.
    V016 when the clone is shallow or `HEAD` is unborn, or when git cannot be read.
    """
    path = str(collection.manifest)
    try:
        if history_unavailable(top):
            message = "git history is shallow or absent: the history check was skipped"
            return (Finding("V016", "warning", path, 0, message),)
        directory = collection.directory.relative_to(top).as_posix()
        first, later = verified_history(top, directory)
    except HistoryError as error:
        message = f"git history could not be read ({error}): the history check was skipped"
        return (Finding("V016", "warning", path, 0, message),)
    found = [
        Finding("V007", "error", path, 0, f"verified fact {fact_id} changed at {where}")
        for fact_id, where in history_offenders(first, later, working, unchecked).items()
    ]
    return (*found, *predicate_type_findings(top, collection, first))
