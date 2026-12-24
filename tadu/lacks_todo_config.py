"""Tell a task backlog that lost its configuration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX, TODO_CONFIG, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def lacks_todo_config(root: Path) -> bool:
    """True when todo/ holds task files (t-*.json in its own folders) but no tadu.json."""
    todo = root / TODO_DIR
    return not (todo / TODO_CONFIG).exists() and any(
        next((todo / folder).rglob(f"t-*{TASK_SUFFIX}"), None)
        for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
    )
