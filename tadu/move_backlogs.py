"""Find the two backlogs a move works on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_backlog_dir import task_backlog_dir
from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    from pathlib import Path


def move_backlogs(root: str, to: str) -> tuple[Path, Path]:
    """The todo folders of both roots; TaskCommandError unless they are two task backlogs.

    Called before any lock is taken: locking one directory twice would wait for itself.
    """
    source, target = task_backlog_dir(root), task_backlog_dir(to)
    if source.samefile(target):
        msg = f"--to {to} is the backlog the task is already in"
        raise TaskCommandError(msg)
    return source, target
