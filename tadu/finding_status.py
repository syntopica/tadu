"""The computed status of a finding; never stored."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding_supports import finding_supports

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex


def finding_status(index: RecordIndex, finding_id: str, today: date) -> str:
    """`corrected` by another finding, `review` when something under it moved, else `held`."""
    if index.corrected.get(finding_id):
        return "corrected"
    supports = finding_supports(index.findings[finding_id][1], index, today)
    return "held" if all(s.state == "unchanged" for s in supports) else "review"
