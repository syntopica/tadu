"""The secrets one fact file's text seems to hold: V015."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.secret_lines import secret_lines

if TYPE_CHECKING:
    from pathlib import Path


def fact_secret_findings(path: Path, text: str) -> tuple[Finding, ...]:
    """One V015 for each line that looks like a secret; the value is never shown."""
    return tuple(
        Finding(
            "V015",
            "warning",
            str(path),
            n,
            f"looks like {kind}; do not commit secrets (value not shown)",
        )
        for n, kind in secret_lines(text)
    )
