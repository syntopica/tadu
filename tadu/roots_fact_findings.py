"""The fact findings of every distinct git checkout the roots lie in."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.checkout_fact_findings import checkout_fact_findings
from tadu.checkout_top import checkout_top
from tadu.relocate_findings import relocate_findings

if TYPE_CHECKING:
    from datetime import date

    from tadu.finding import Finding


def roots_fact_findings(paths: tuple[str, ...], today: date) -> list[Finding]:
    """Once per checkout, in the order the roots are given; a root outside git has none."""
    seen: set[Path] = set()
    found: list[Finding] = []
    for raw in paths:
        root = Path(raw)
        top = checkout_top(root) if root.is_dir() else None
        if top is None or top in seen:
            continue
        seen.add(top)
        found += relocate_findings(checkout_fact_findings(top, today), root)
    return found
