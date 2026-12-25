"""Tell a task backlog that lost its configuration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.holds_task_files import holds_task_files
from tadu.todo_folder import todo_folder
from tadu.todo_layout import TODO_CONFIG

if TYPE_CHECKING:
    from pathlib import Path


def lacks_todo_config(root: Path) -> bool:
    """True when the todo folder holds task files (t-*.json in its own folders) but no tadu.json."""
    todo = todo_folder(root)
    return not (todo / TODO_CONFIG).exists() and holds_task_files(todo)
