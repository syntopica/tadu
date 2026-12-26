"""The fact findings of every distinct git checkout the roots lie in."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.checkout_fact_findings import checkout_fact_findings
from tadu.checkout_top import checkout_top
from tadu.finding import Finding
from tadu.git_refusal import git_refusal
from tadu.ordered_reads import ordered_reads
from tadu.relocate_findings import relocate_findings

if TYPE_CHECKING:
    from datetime import date


def roots_fact_findings(paths: tuple[str, ...], today: date) -> list[Finding]:
    """Once per checkout, in the order the roots are given; a root outside git has none.

    A checkout git refuses is an error: nothing says whether it holds facts.
    """
    pending: dict[Path, tuple[int, Path]] = {}
    groups: list[tuple[Finding, ...]] = []
    for raw in paths:
        root = Path(raw)
        refusal = git_refusal(root) if root.is_dir() else None
        if refusal is not None:
            message = f"git cannot read this checkout, so its facts were not checked: {refusal}"
            groups.append((Finding("E002", "error", str(root), 0, message),))
            continue
        top = checkout_top(root) if root.is_dir() else None
        if top is not None and top not in pending:
            # keys: a checkout top, only added when it is not there yet
            pending[top] = (len(groups), root)
            groups.append(())
    checks = ordered_reads(lambda top: checkout_fact_findings(top, today), tuple(pending))
    for (index, root), findings in zip(pending.values(), checks, strict=True):
        # keys: the place kept for this checkout above, filled once
        groups[index] = relocate_findings(findings, root)
    return [finding for group in groups for finding in group]
