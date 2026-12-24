"""The short form of every task id of a backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.short_keys import short_keys
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def short_task_ids(todo: Path) -> dict[str, str]:
    """Each id to its shortest prefix no other task shares, from file names; nothing is parsed.

    Messages print it, and any command accepts it back. The id of a missing task is not here.
    """
    return short_keys(
        tuple(
            path.stem  # path-name: the file stem is the task id, unique within one backlog
            for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
            for path in (todo / folder).rglob(f"*{TASK_SUFFIX}")
        )
    )
