"""Every doctor finding for the findings and checks of one collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.correction_findings import correction_findings
from tadu.read_json_folder import read_json_folder
from tadu.record_file_findings import record_file_findings
from tadu.record_kinds import RECORD_KINDS
from tadu.support_findings import support_findings

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.finding import Finding
    from tadu.record_index import RecordIndex


def collection_record_findings(
    collection: FactCollection, index: RecordIndex, today: date
) -> tuple[Finding, ...]:
    """The V codes of each file, then N001 to N004 of each finding that can be read."""
    found: list[Finding] = []
    for kind in RECORD_KINDS.values():
        for file in read_json_folder(collection.directory, kind.folder):
            own = record_file_findings(file, kind, collection)
            found += own
            readable = file.data is not None and not any(f.code in ("V001", "V002") for f in own)
            if readable and file.data is not None and kind.name == "finding":
                found += support_findings(file.path, file.data, index, today)
                found += correction_findings(file.path, file.data, collection, index)
    return tuple(found)
