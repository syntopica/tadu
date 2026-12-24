"""The task files of a backlog that a change to its folders may rely on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checked_task_files import checked_task_files
from tadu.is_valid_task_file import is_valid_task_file

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def valid_task_files(todo: Path) -> tuple[TaskFile, ...]:
    """Every readable file of open/, closed/ and archive/ whose fields doctor accepts."""
    checked = checked_task_files(todo)
    return tuple(file for file, own in checked if file and is_valid_task_file(file, own))
