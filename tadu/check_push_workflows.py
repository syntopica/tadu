"""Check that a push of the backlog alone does not start the repository's workflows."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.read_text_exact import read_text_exact
from tadu.runs_on_every_push import runs_on_every_push

if TYPE_CHECKING:
    from pathlib import Path


def check_push_workflows(root: Path) -> tuple[Finding, ...]:
    """P001 for each GitHub Actions workflow that runs when a push changes only `.tadu/`."""
    message = (
        "a push that changes only .tadu/ runs this workflow, deployments included; add "
        "paths-ignore: ['.tadu/**'] under push, or skip its jobs as docs/doctor.md shows"
    )
    return tuple(
        Finding("P001", "warning", str(path), 0, message)
        for path in sorted((root / ".github" / "workflows").glob("*.y*ml"))
        if runs_on_every_push(read_text_exact(path))
    )
