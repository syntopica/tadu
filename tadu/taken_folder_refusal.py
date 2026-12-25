"""Decide whether the place of .tadu/ is free."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import LEGACY_TODO_DIR, TODO_CONFIG, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def taken_folder_refusal(root: Path) -> str | None:
    """Why .tadu/ is not a place to write to: a link, or something else is there. Or None."""
    todo = root / TODO_DIR
    if todo.is_symlink() or (root / LEGACY_TODO_DIR).is_symlink():
        return f"{TODO_DIR}/ or {LEGACY_TODO_DIR}/ is a symbolic link; replace it with the folder"
    if not todo.exists() or (todo / TODO_CONFIG).is_file():
        return None
    if todo.is_dir() and not any(todo.iterdir()):
        return None
    return f"{TODO_DIR}/ already exists; move it away first"
