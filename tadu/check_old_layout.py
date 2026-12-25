"""The doctor check for a backlog, or part of one, outside .tadu/."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.plan_backlog_move import plan_backlog_move
from tadu.todo_layout import TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def check_old_layout(root: Path) -> tuple[Finding, ...]:
    """C008 when `tadu migrate` has something to move to .tadu/."""
    plan = plan_backlog_move(root)
    if not plan:
        return ()
    message = f"the backlog belongs in {TODO_DIR}/; tadu migrate --write moves all of it there"
    return (Finding("C008", "warning", str(root), 0, message),)
