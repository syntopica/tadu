"""Find the task directory a command is about to change."""

from __future__ import annotations

from pathlib import Path

from tadu.is_task_backlog import is_task_backlog
from tadu.link_refusal import link_refusal
from tadu.task_command_error import TaskCommandError
from tadu.todo_folder import todo_folder


def task_backlog_dir(root: str) -> Path:
    """The todo folder when root holds a task backlog without links; TaskCommandError otherwise."""
    path = Path(root)
    if not is_task_backlog(path):
        msg = f"{root}: no .tadu/tadu.json; run tadu migrate, or tadu init --format 2"
        raise TaskCommandError(msg)
    todo = todo_folder(path)
    if refusal := link_refusal(path, [todo]):
        raise TaskCommandError(refusal)
    return todo
