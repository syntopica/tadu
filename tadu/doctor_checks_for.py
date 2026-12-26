"""Pick the doctor checks for a repository's backlog format."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_history_index import check_history_index
from tadu.check_leftover_files import check_leftover_files
from tadu.check_old_layout import check_old_layout
from tadu.check_push_workflows import check_push_workflows
from tadu.check_rule_block import check_rule_block
from tadu.check_task_backlog import check_task_backlog
from tadu.check_vercel_build import check_vercel_build
from tadu.doctor_checks import DOCTOR_CHECKS
from tadu.is_task_backlog import is_task_backlog
from tadu.lacks_todo_config import lacks_todo_config

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tadu.finding import Finding


def doctor_checks_for(root: Path) -> tuple[Callable[[Path], tuple[Finding, ...]], ...]:
    """The task backlog checks when root holds a task backlog, else the Markdown checks.

    Both when task files without .tadu/tadu.json (C001) sit beside a TODO.md: which of the two is
    the backlog cannot be told.
    """
    lost = lacks_todo_config(root)
    if lost and (root / "TODO.md").is_file():
        return (check_task_backlog, *DOCTOR_CHECKS)
    if lost or is_task_backlog(root):
        return (
            check_task_backlog,
            check_old_layout,
            check_history_index,
            check_rule_block,
            check_push_workflows,
            check_vercel_build,
            check_leftover_files,
        )
    return DOCTOR_CHECKS
