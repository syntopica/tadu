"""Decide whether the place of .tadu/ is free."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.linked_paths import linked_paths
from tadu.todo_layout import TODO_CONFIG, TODO_DIR, TODO_DIRS

if TYPE_CHECKING:
    from pathlib import Path


def taken_folder_refusal(root: Path) -> str | None:
    """Why .tadu/ is not a place to write to: a link, or something else is there. Or None."""
    links = [link for name in TODO_DIRS for link in linked_paths(root / name)]
    if links:
        name = links[0].relative_to(root).as_posix()
        return f"{name} is a symbolic link; replace it with what it points to"
    todo = root / TODO_DIR
    if not todo.exists() or (todo / TODO_CONFIG).is_file():
        return None
    if todo.is_dir() and not any(todo.iterdir()):
        return None
    return f"{TODO_DIR}/ already exists; move it away first"
