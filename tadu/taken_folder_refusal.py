"""Decide whether the place of .tadu/ is free."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.link_refusal import link_refusal
from tadu.todo_layout import TODO_CONFIG, TODO_DIR, TODO_DIRS

if TYPE_CHECKING:
    from pathlib import Path


def taken_folder_refusal(root: Path) -> str | None:
    """Why .tadu/ is not a place to write to: a link, or something else is there. Or None."""
    if refusal := link_refusal(root, [root / name for name in TODO_DIRS]):
        return refusal
    todo = root / TODO_DIR
    if not todo.exists() or (todo / TODO_CONFIG).is_file():
        return None
    if todo.is_dir() and not any(todo.iterdir()):
        return None
    return f"{TODO_DIR}/ already exists; move it away first"
