"""Find the open task a move starts from."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.locate_task import locate_task
from tadu.read_named_task import read_named_task
from tadu.task_command_error import TaskCommandError
from tadu.task_paths import task_paths
from tadu.task_states import OPEN_TASK_STATES
from tadu.todo_layout import CLOSED_DIR, OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def move_source(todo: Path, key: str) -> tuple[TaskFile, TaskFile | None]:
    """The open file, and the closed one when a move stopped before deleting the open one."""
    paths = task_paths(todo, key)
    if [path.parent for path in paths] == [todo / OPEN_DIR, todo / CLOSED_DIR]:
        opened, closed = read_named_task(paths[0]), read_named_task(paths[1])
        if "moved_to" in closed.task:
            return opened, closed
    file = locate_task(todo, key)
    if file.task.get("state") not in OPEN_TASK_STATES:
        raise TaskCommandError(closed_task_refusal(todo, file.task))
    return file, None
