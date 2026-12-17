"""What doctor says about the facts and checks under one finding."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.finding_supports import finding_supports

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.record_index import RecordIndex

_CODES = {
    "superseded": ("N001", "error"),
    "retracted": ("N001", "error"),
    "refuted": ("N001", "error"),
    "dropped": ("N001", "error"),
    "stale": ("N002", "warning"),
    "edited": ("N003", "error"),
    "unknown": ("N004", "error"),
}


def support_findings(
    path: Path, finding: dict[str, object], index: RecordIndex, today: date
) -> tuple[Finding, ...]:
    """N001 to N004, one per fact or check that moved; only N004 for a corrected finding."""
    corrected = bool(index.corrected.get(str(finding["id"])))
    return tuple(
        Finding(*_CODES[s.state], str(path), 0, f"review it: {s.id} is {s.message}")
        for s in finding_supports(finding, index, today)
        if s.state in _CODES and (s.state == "unknown" or not corrected)
    )
