"""The moves an archive policy calls for, for `tadu archive` and for doctor's C006."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.copied_task_files import copied_task_files
from tadu.planned_archive_moves import planned_archive_moves
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.task_file import TaskFile


def archive_moves(
    files: tuple[TaskFile, ...], todo: Path, policy: dict[str, object], today: date
) -> tuple[tuple[Path, Path], ...]:
    """The moves planned_archive_moves plans among a backlog's valid task files.

    A task with several files (doctor's J007) has none: a move could replace another copy, or
    take the closed one from a close that stopped halfway.
    """
    copied = copied_task_files(todo)
    # path-name: the file stem is the task id, unique within one backlog
    files = tuple(file for file in files if file.path.name not in copied)
    closed = tuple(file for file in files if file.path.parent == todo / CLOSED_DIR)
    archived = tuple(file for file in files if file.path.is_relative_to(todo / ARCHIVE_DIR))
    return planned_archive_moves((closed, archived), todo, policy, today)
