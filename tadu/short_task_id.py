"""The short form of one task id."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.short_task_ids import short_task_ids

if TYPE_CHECKING:
    from pathlib import Path


def short_task_id(todo: Path, task_id: str) -> str:
    """The shortest prefix that names the task in its backlog; the id itself when it has no file."""
    return short_task_ids(todo).get(task_id, task_id)
