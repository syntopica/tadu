"""Find task files by name in the folders of a backlog that hold tasks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def task_folder_files(todo: Path, pattern: str) -> list[Path]:
    """The files in open/, closed/ and archive/, in that order, whose id matches the pattern.

    Anything else below the todo folder, such as a copy a person keeps, is no task.
    """
    return [
        path
        for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
        for path in sorted((todo / folder).rglob(f"{pattern}{TASK_SUFFIX}"))
    ]
