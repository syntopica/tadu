"""What doctor says about one finding or check file on its own."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.evidence_entry_problems import evidence_entry_problems
from tadu.fact_evidence_severity import FACT_EVIDENCE_SEVERITY
from tadu.fact_secret_findings import fact_secret_findings
from tadu.finding import Finding
from tadu.record_problems import record_problems
from tadu.unreadable_file_findings import unreadable_file_findings

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile
    from tadu.record_kind import RecordKind


def record_file_findings(
    file: FactFile, kind: RecordKind, collection: FactCollection
) -> tuple[Finding, ...]:
    """V001 or V002, which end the checks, else V003, V004, V005, V009, V015 and V020."""
    path, data = str(file.path), file.data
    stopped = unreadable_file_findings(file)
    if stopped or data is None:
        return stopped
    broken, undeclared = record_problems(data, kind, collection)
    if broken:
        return (Finding("V001", "error", path, 0, "; ".join(broken)),)
    found = [Finding("V005", "error", path, 0, p) for p in undeclared]
    if file.path.stem != data["id"]:
        found.append(Finding("V004", "error", path, 0, f"file name differs from id {data['id']}"))
    text = file.path.read_text(encoding="utf-8")
    if text != canonical_fact_text(data, kind.keys):
        found.append(Finding("V003", "warning", path, 0, "not in canonical form; run tadu fmt"))
    found += [
        Finding(code, FACT_EVIDENCE_SEVERITY[code], path, 0, message)
        for code, message in evidence_entry_problems(collection, data)
    ]
    return (*found, *fact_secret_findings(file.path, text))
