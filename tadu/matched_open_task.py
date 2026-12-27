"""Find the open task a title text names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.load_task_files import load_task_files
from tadu.short_task_ids import short_task_ids
from tadu.task_command_error import TaskCommandError
from tadu.task_str import task_str
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path


def matched_open_task(todo: Path, match: str) -> str:
    """The id of the one task in open/ whose title contains the text, else TaskCommandError."""
    files, _ = load_task_files(todo, (OPEN_DIR,))
    candidates = [file for file in files if match in (task_str(file.task, "title") or "")]
    if len(candidates) == 1:
        return candidates[0].path.stem  # path-name: the file stem is the task id
    short = short_task_ids(todo) if candidates else {}
    names = ", ".join(
        # path-name: the file stem is the task id
        f"{short[file.path.stem]} {task_str(file.task, 'title')!r}"
        for file in candidates
    )
    msg = f"{len(candidates)} open tasks match {match!r}" + (f": {names}" if names else "")
    raise TaskCommandError(msg)
