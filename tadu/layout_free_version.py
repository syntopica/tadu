"""A task file's version, without the folder its backlog was in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_todo_folder import task_todo_folder

if TYPE_CHECKING:
    from tadu.task_versions import Version


def layout_free_version(version: Version) -> Version:
    """The version with its path inside the todo folder.

    Moving a backlog from todo/ to .tadu/ leaves it equal, so the move is no change of a task.
    """
    if version is None:
        return None
    path, text = version
    return path.removeprefix(f"{task_todo_folder(path)}/"), text
