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
    """The task in the file; TaskCommandError, saying why, when it cannot be read.

    Also when the file is not named by its task's id (doctor's J005): a change is written to the
    file of that id, which may be another task's.
    """
    try:
        file = read_task_file(path)
    except (TaskFileError, UnreadableFileError) as error:
        raise TaskCommandError(str(error)) from error
    held = file.task.get("id")
    # path-name: a task file is named by its id
    if held != path.stem:
        # path-name: the message names the file
        msg = f"{path.name}: holds the id {held!r}, not that of its name; fix it by hand"
        raise TaskCommandError(msg)
    return file
