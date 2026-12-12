"""The findings of one fact file's record: V001, V002, V005, V017 and V021."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_problem_code import fact_problem_code
from tadu.fact_problems import fact_problems
from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile

_VERSION = 2
_UNCHECKED_SEAL = "sha256:" + "0" * 64


def fact_record_findings(file: FactFile, collection: FactCollection) -> tuple[Finding, ...]:
    """V001 when the file is unreadable or breaks the state rules (all its problems in one finding).

    V002 for a newer envelope, which stops the checks there. A sound structure then gets one
    finding per declaration, null or tripwire problem. An unknown seal algorithm is V010's.
    """
    path = str(file.path)
    data = file.data
    if data is None:
        return (Finding("V001", "error", path, 0, str(file.problem)),)
    version = data.get("tadu")
    if type(version) is int and version > _VERSION:
        message = (
            f"written by tadu format {version}; this tool knows {_VERSION} and will not rewrite it"
        )
        return (Finding("V002", "warning", path, 0, message),)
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
