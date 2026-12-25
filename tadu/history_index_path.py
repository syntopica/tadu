"""Find the conversation coverage index of a repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_folder import todo_folder
from tadu.todo_layout import HISTORY_INDEX, ROOT_HISTORY_INDEX

if TYPE_CHECKING:
    from pathlib import Path


def history_index_path(root: Path) -> Path:
    """The index in the backlog folder, else where a TODO.md and tadu 0.2 have it."""
    path = todo_folder(root) / HISTORY_INDEX
    return path if path.is_file() else root / ROOT_HISTORY_INDEX
