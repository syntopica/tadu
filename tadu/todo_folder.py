"""Find the folder a repository keeps its task backlog in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.holds_task_files import holds_task_files
from tadu.todo_layout import LEGACY_TODO_DIR, TODO_CONFIG, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def todo_folder(root: Path) -> Path:
    """`.tadu/`, or `todo/` when the backlog is still there; `.tadu/` when there is none yet.

    A `todo/` of something else, with neither tadu.json nor task files, is not a backlog.
    """
    folder, legacy = root / TODO_DIR, root / LEGACY_TODO_DIR
    if (folder / TODO_CONFIG).is_file() or not legacy.is_dir():
        return folder
    return legacy if (legacy / TODO_CONFIG).is_file() or holds_task_files(legacy) else folder
