"""The findings of one fact file's record: V001, V002, V005, V017 and V021."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_problem_code import fact_problem_code
from tadu.fact_problems import fact_problems
from tadu.finding import Finding
from tadu.unreadable_file_findings import unreadable_file_findings

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile

_UNCHECKED_SEAL = "sha256:" + "0" * 64


def fact_record_findings(file: FactFile, collection: FactCollection) -> tuple[Finding, ...]:
    """V001 when the file is unreadable or breaks the state rules (all its problems in one finding).

    V002 for a newer envelope, which stops the checks there. A sound structure then gets one
    finding per declaration, null or tripwire problem. An unknown seal algorithm is V010's.
    """
    path, data = str(file.path), file.data
    stopped = unreadable_file_findings(file)
    if stopped or data is None:
        return stopped
    seal = data.get("seal")
    judged = (
        {**data, "seal": _UNCHECKED_SEAL}
        if isinstance(seal, str) and not seal.startswith("sha256:")
        else data
    )
    problems = fact_problems(judged, collection)
    structural = [p for p in problems if fact_problem_code(p) == "V001"]
    if structural:
        return (Finding("V001", "error", path, 0, "; ".join(structural)),)
    return tuple(Finding(fact_problem_code(p), "error", path, 0, p) for p in problems)
