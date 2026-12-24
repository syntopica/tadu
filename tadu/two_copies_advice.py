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
    if stopped_reopen_reason(opened.task, closed.task) is not None:
        folder = closed.path.parent.relative_to(todo).as_posix()
        return (
            f"a reopen that stopped halfway leaves the task in open/ and {folder}/: "
            f"run tadu reopen {task_id} again to finish it"
        )
    if closed.path.parent != todo / CLOSED_DIR:
        return None
    return (
        "a close that stopped halfway leaves the task in open/ and closed/: "
        f"run tadu close --id {task_id} again to finish it"
    )
