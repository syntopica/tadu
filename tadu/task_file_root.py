"""Find the repository a task file (format v2) belongs to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import HISTORY_INDEX, TASK_SUFFIX, TODO_CONFIG, TODO_DIRS

if TYPE_CHECKING:
    from pathlib import Path


def task_file_root(path: Path) -> Path | None:
    """The directory holding the todo folder with tadu.json above one of its files, or None."""
    # path-name: the history index has one name, whichever backlog holds it
    if path.suffix != TASK_SUFFIX and path.name != HISTORY_INDEX:
        return None
    for directory in path.parents:
        # path-name: tests for the todo folder together with its tadu.json, both under one repository
        if directory.name in TODO_DIRS and (directory / TODO_CONFIG).is_file():
            return directory.parent
    return None
