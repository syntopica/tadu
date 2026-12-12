"""Give findings the path style of the root they were asked for."""

from __future__ import annotations

import os
from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.finding import Finding


def relocate_findings(findings: tuple[Finding, ...], root: Path) -> tuple[Finding, ...]:
    """Each absolute path rewritten relative to `root` as the user typed it, like a task finding's."""
    real = root.resolve()
    return tuple(replace(f, path=str(root / os.path.relpath(f.path, real))) for f in findings)
