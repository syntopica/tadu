"""Find the copy a move already wrote."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_named_task import read_named_task
from tadu.todo_layout import TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def moved_copy(todo: Path, task_id: str) -> TaskFile | None:
    """The file of the id in any folder of the backlog, or None."""
    return next((read_named_task(path) for path in todo.rglob(f"{task_id}{TASK_SUFFIX}")), None)
