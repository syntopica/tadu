"""Find why a task file is not where a closing is believed."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.task_location_finding import task_location_finding
from tadu.task_states import OPEN_TASK_STATES
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR

if TYPE_CHECKING:
    from tadu.task_file import TaskFile


def task_place_problem(file: TaskFile) -> str | None:
    """For a valid task whose path is relative to todo/; None when it is in place.

    Stricter than task_location_finding, which lets a closed task sit in any other folder.
    """
    if finding := task_location_finding(file, Path()):
        return finding.message
    state, closed = str(file.task["state"]), str(file.task.get("closed"))
    folders = file.path.parts[:-1]
    places = ((CLOSED_DIR,), (ARCHIVE_DIR, closed[:4]), (ARCHIVE_DIR, closed[:4], closed[5:7]))
    if state in OPEN_TASK_STATES or folders in places:
        return None
    return f"{state} task in {'/'.join(folders)}/"
