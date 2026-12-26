"""Find the closed task a reopen starts from."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.locate_task import locate_task
from tadu.read_named_task import read_named_task
from tadu.short_task_id import short_task_id
from tadu.stopped_reopen_reason import stopped_reopen_reason
from tadu.task_command_error import TaskCommandError
from tadu.task_paths import task_paths
from tadu.task_states import OPEN_TASK_STATES
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def reopen_source(todo: Path, key: str, reason: str) -> tuple[TaskFile, TaskFile | None]:
    """The closed file, and the open one when a reopen for the same reason stopped halfway."""
    paths = task_paths(todo, key)
    if len(paths) > 1 and paths[0].parent == todo / OPEN_DIR:
        opened, closed = read_named_task(paths[0]), read_named_task(paths[1])
        given = stopped_reopen_reason(opened.task, closed.task)
        if given == reason:
            return closed, opened
        if given is not None:
            # path-name: the file stem is the task id
            name = short_task_id(todo, closed.path.stem)
            msg = f"{name}: half reopened for the reason {given!r}; give that reason"
            raise TaskCommandError(msg)
    file = locate_task(todo, key)
    if file.task.get("state") in OPEN_TASK_STATES:
        # path-name: the file stem is the task id
        msg = f"{short_task_id(todo, file.path.stem)} is {file.task['state']}, not closed"
        raise TaskCommandError(msg)
    if "moved_to" in file.task:
        raise TaskCommandError(closed_task_refusal(todo, file.task))
    return file, None
