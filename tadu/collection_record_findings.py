"""Every doctor finding for the findings, checks and assessments of one collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_target_findings import assessment_target_findings
from tadu.correction_findings import correction_findings
from tadu.read_record_files import read_record_files
from tadu.record_file_findings import record_file_findings
from tadu.stored_record_kinds import STORED_RECORD_KINDS
from tadu.support_findings import support_findings

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.finding import Finding
    from tadu.record_index import RecordIndex


def collection_record_findings(
    collection: FactCollection, index: RecordIndex, today: date
) -> tuple[Finding, ...]:
    """The V codes of each file, then N001 to N004 of each finding and A001 of each assessment."""
    found: list[Finding] = []
    for kind in STORED_RECORD_KINDS.values():
        for file in read_record_files(collection.directory, kind):
            own = record_file_findings(file, kind, collection)
            found += own
            if file.data is None or any(f.code in ("V001", "V002") for f in own):
                continue
            if kind.name == "finding":
                found += support_findings(file.path, file.data, index, today)
                found += correction_findings(file.path, file.data, collection, index)
            elif kind.name == "assessment":
                found += assessment_target_findings(file.path, file.data, collection, index)
    return tuple(found)
