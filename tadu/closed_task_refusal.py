"""Refuse a change to a closed task."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.moved_to_text import moved_to_text
from tadu.short_task_id import short_task_id

if TYPE_CHECKING:
    from pathlib import Path


def closed_task_refusal(todo: Path, task: dict[str, object]) -> str:
    """The message, naming the command that brings the task back, or where a moved one is."""
    name = short_task_id(todo, str(task["id"]))
    moved = moved_to_text(task)
    if moved:
        return f"{name} was moved to {moved}; work on it there"
    return f'{name} is {task.get("state", "closed")}; tadu reopen {name} --reason "<why>" brings it back'
