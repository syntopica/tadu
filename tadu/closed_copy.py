"""Find the closed copy of an open task."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_named_task import read_named_task
from tadu.short_task_id import short_task_id
from tadu.stopped_reopen_reason import stopped_reopen_reason
from tadu.task_command_error import TaskCommandError
from tadu.todo_layout import CLOSED_DIR, OPEN_DIR
from tadu.two_copies_advice import two_copies_advice

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def closed_copy(todo: Path, opened: TaskFile) -> TaskFile | None:
    """The closed/ file of a task in open/: there when a close stopped before deleting it.

    TaskCommandError when a stopped reopen or move left it: only running that again finishes it.
    """
    if opened.path.parent != todo / OPEN_DIR:
        return None
    # path-name: a close moves a task file to closed/ under the same name
    path = todo / CLOSED_DIR / opened.path.name
    if not path.is_file():
        return None
    closed = read_named_task(path)
    if "moved_to" in closed.task or stopped_reopen_reason(opened.task, closed.task) is not None:
        # path-name: the file stem is the task id
        msg = f"{short_task_id(todo, path.stem)}: {two_copies_advice(opened, closed, todo)}"
        raise TaskCommandError(msg)
    return closed
