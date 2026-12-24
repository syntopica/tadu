"""The evidence findings of open and verified facts: V008, V009, V010, V019 and V020."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_source import check_source
from tadu.fact_evidence_severity import FACT_EVIDENCE_SEVERITY
from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile


def fact_evidence_findings(
    collection: FactCollection, sound: tuple[tuple[FactFile, dict[str, object]], ...]
) -> tuple[Finding, ...]:
    """The machine checks of every source of every claimed and verified fact.

    A claimed fact is still being written, so its findings are warnings; `fact verify` refuses it.
    """
    found: list[Finding] = []
    for file, data in sound:
        sources = data.get("sources")
        claimed = data.get("state") == "claimed"
        if not (claimed or data.get("state") == "verified") or not isinstance(sources, list):
            continue
        for number, source in enumerate(sources):
            checked = check_source(collection, source) if isinstance(source, dict) else None
            if checked is not None and checked.problem_code is not None:
                code = checked.problem_code
                severity = "warning" if claimed else FACT_EVIDENCE_SEVERITY[code]
                message = f"sources[{number}]: {checked.message}"
                found.append(Finding(code, severity, str(file.path), 0, message))
    return tuple(found)
