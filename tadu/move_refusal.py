"""Say why a task cannot leave its backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.load_task_files import load_task_files
from tadu.short_task_ids import short_task_ids
from tadu.source_mark_pattern import SOURCE_MARK_PATTERN
from tadu.task_relations import task_relations
from tadu.task_strings import task_strings
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path

HOLDING = ("blocked_by", "parent")


def move_refusal(todo: Path, task: dict[str, object]) -> str | None:
    """What ties the task to this repository, and how to undo it; None when nothing does.

    Relations hold only inside one backlog, and an adopted source is followed through the
    task that carries its mark.
    """
    short = short_task_ids(todo)
    name = short[str(task["id"])]
    held = ", ".join(f"{key} {short.get(target, target)}" for key, target in task_relations(task))
    if held:
        return f"{name} has {held}: a relation cannot leave the repository; remove it with tadu set"
    files, _ = load_task_files(todo, (OPEN_DIR,))
    waiting = ", ".join(
        # path-name: the file stem is the task id
        f"{short[file.path.stem]} ({key})"
        for file in files
        for key, target in task_relations(file.task)
        if key in HOLDING and target == task["id"]
    )
    if waiting:
        return f"open tasks name {name}: {waiting}; change them with tadu set first"
    if any(SOURCE_MARK_PATTERN.fullmatch(link) for link in task_strings(task, "links")):
        return f"{name} is linked to an adopted source; tadu release that source first"
    return None
