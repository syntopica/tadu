"""What reopening a task means for the tasks it is related to by blocked_by."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.load_task_files import load_task_files
from tadu.short_task_ids import short_task_ids
from tadu.task_str import task_str
from tadu.task_strings import task_strings
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path


def reopen_report(todo: Path, task: dict[str, object]) -> tuple[str, ...]:
    """One line per open task that waits on it without being blocked, or that it waits on."""
    files, _ = load_task_files(todo, (OPEN_DIR,))
    own, waits_on = task["id"], task_strings(task, "blocked_by")
    lines: list[str] = []
    short = short_task_ids(todo)
    for file in files:
        # path-name: the file stem is the task id
        name = f"{short[file.path.stem]} {task_str(file.task, 'title')!r}"
        state = file.task.get("state")
        if own in task_strings(file.task, "blocked_by") and state != "blocked":
            lines.append(f"  {name} waits on this task but is {state}: decide whether to block it")
        elif file.path.stem in waits_on:  # path-name: the file stem is the task id
            lines.append(f"  this task still waits on {name}: decide whether to block it")
    return tuple(lines)
