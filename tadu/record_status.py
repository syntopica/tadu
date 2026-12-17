"""The status of a fact, finding or check."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_status import fact_status
from tadu.finding_status import finding_status

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex


def record_status(index: RecordIndex, record_id: str, today: date) -> str:
    """The computed status of a fact or finding, the stored one of a check."""
    if record_id in index.findings:
        return finding_status(index, record_id, today)
    if record_id in index.checks:
        return str(index.checks[record_id][1]["status"])
    return fact_status(index.facts, record_id, today)
