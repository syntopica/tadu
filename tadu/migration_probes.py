"""Where the text of each format 1 file goes in the task backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_move import BacklogMove
from tadu.migration_files import migration_files
from tadu.todo_folder import todo_folder
from tadu.todo_layout import (
    CLOSED_DIR,
    HISTORY_INDEX,
    OPEN_DIR,
    ROOT_HISTORY_INDEX,
    TODO_CONFIG,
)

if TYPE_CHECKING:
    from pathlib import Path


def migration_probes(root: Path) -> BacklogMove:
    """Each file and a path like those its text goes to, for ignored_move_refusal to compare.

    Nothing moves by it: an item becomes a file of its own, so the names are examples.
    """
    todo = todo_folder(root)
    pairs = []
    for file, name in migration_files(root):
        folders = (OPEN_DIR, CLOSED_DIR) if name == "TODO.md" else (CLOSED_DIR,)
        pairs += [(file, todo / folder / "t-new.json") for folder in folders]
        pairs.append((file, todo / TODO_CONFIG))
    index = root / ROOT_HISTORY_INDEX
    if index.is_file():
        pairs.append((index, todo / HISTORY_INDEX))
    return BacklogMove(renames=tuple(pairs))
