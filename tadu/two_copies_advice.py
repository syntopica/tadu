"""What finishes the change that left a task in two folders."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.short_task_id import short_task_id
from tadu.stopped_reopen_reason import stopped_reopen_reason
from tadu.todo_layout import CLOSED_DIR, OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def two_copies_advice(opened: TaskFile, closed: TaskFile, todo: Path) -> str | None:
    """Which stopped command leaves these two files, and how to finish it; None when none does."""
    if opened.path.parent != todo / OPEN_DIR:
        return None
    task_id = short_task_id(todo, closed.path.stem)  # path-name: the file stem is the task id
    folder = closed.path.parent.relative_to(todo).as_posix()
    stopped, command = "close", f"close --id {task_id}"
    if stopped_reopen_reason(opened.task, closed.task) is not None:
        stopped, command = "reopen", f"reopen {task_id}"
    elif folder != CLOSED_DIR:
        return None
    elif "moved_to" in closed.task:
        stopped, command = "move", f"move {task_id} --to <the same repository>"
    return (
        f"a {stopped} that stopped halfway leaves the task in open/ and {folder}/: "
        f"run tadu {command} again to finish it"
    )
