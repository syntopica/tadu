"""Read the file of a task a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_task_file import read_task_file
from tadu.task_command_error import TaskCommandError
from tadu.task_file_error import TaskFileError
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def read_named_task(path: Path) -> TaskFile:
    """The task in the file; TaskCommandError, saying why, when it cannot be read."""
    try:
        return read_task_file(path)
    except (TaskFileError, UnreadableFileError) as error:
        raise TaskCommandError(str(error)) from error
