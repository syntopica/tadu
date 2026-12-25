"""Tell whether a todo folder holds task files."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def holds_task_files(todo: Path) -> bool:
    """True when open/, closed/ or archive/ under `todo` holds a t-*.json file."""
    return any(
        next((todo / folder).rglob(f"t-*{TASK_SUFFIX}"), None)
        for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
    )
