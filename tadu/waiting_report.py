"""What closing a task means for the tasks that wait on it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.load_task_files import load_task_files
from tadu.short_task_ids import short_task_ids
from tadu.task_str import task_str
from tadu.task_strings import task_strings
from tadu.todo_layout import OPEN_DIR
from tadu.waiting_outcome import waiting_outcome

if TYPE_CHECKING:
    from pathlib import Path


def waiting_report(todo: Path, closed: dict[str, object]) -> tuple[str, ...]:
    """One line per open task blocked by the closed one; none of them is changed.

    The agent decides what happens next: whether a freed task really moves to pending.
    """
    files, _ = load_task_files(todo, (OPEN_DIR,))
    own = task_str(closed, "id")
    open_ids = {task_str(file.task, "id") for file in files} - {own}
    waiting = [file for file in files if own in task_strings(file.task, "blocked_by")]
    short = short_task_ids(todo) if waiting else {}
    lines: list[str] = []
    for file in waiting:
        still = [t for t in task_strings(file.task, "blocked_by") if t in open_ids]
        name = short[file.path.stem]  # path-name: the file stem is the task id
        after = waiting_outcome(file.task, closed, still, short)
        lines.append(f"  {name} {task_str(file.task, 'title')!r}{after}")
    return tuple(lines)
