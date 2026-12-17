"""Print the findings that rest on a fact or check."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding_status import finding_status
from tadu.rested_on import rested_on

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex


def print_resting_findings(index: RecordIndex, record_id: str, today: date) -> None:
    """One line per finding that lists `record_id`, with its status; nothing when there is none."""
    for finding_id, (_, finding) in sorted(index.findings.items()):
        if record_id in rested_on(finding):
            status = finding_status(index, finding_id, today)
            print(f"finding: {finding_id} {status} {finding['topic']}/{finding['subject']}")
