"""Check that a task file sits in the folder its state calls for."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.relative_posix import relative_posix
from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def task_location_finding(file: TaskFile, todo: Path) -> Finding | None:
    """A J006 error for a task outside the folders its state allows; None when it is in place.

    An open task belongs directly in open/; a closed one in closed/, or in archive/ under the
    year (or year and month) of its closed date.
    """
    state = task_str(file.task, "state")
    folder = "/".join(relative_posix(file.path, todo).split("/")[:-1])
    closed = task_str(file.task, "closed") or ""
    year = f"{ARCHIVE_DIR}/{closed[:4]}"
    is_open = state in OPEN_TASK_STATES
    allowed = [OPEN_DIR] if is_open else [CLOSED_DIR, year, f"{year}/{closed[5:7]}"]
    if folder in allowed:
        return None
    places = " or ".join(f"{place}/" for place in allowed[:2])
    # path-name: shown to a person, as the folder stands in the repository
    here = folder or todo.name or TODO_DIR
    message = f"{state} task in {here}/; it belongs in {places}"
    return Finding("J006", "error", str(file.path), 0, message)
