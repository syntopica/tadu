"""Name several tasks in a message."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.short_task_ids import short_task_ids

if TYPE_CHECKING:
    from pathlib import Path


def named_tasks(todo: Path, ids: tuple[str, ...]) -> str:
    """The short ids, comma-separated; a missing task keeps its full id."""
    short = short_task_ids(todo) if ids else {}
    return ", ".join(short.get(task_id, task_id) for task_id in ids)
