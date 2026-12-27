"""Plan the move of the conversation index into .tadu/."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_move import BacklogMove
from tadu.todo_layout import HISTORY_INDEX, ROOT_HISTORY_INDEX, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def plan_index_move(root: Path, todo: Path) -> BacklogMove:
    """TODO_HISTORY_INDEX.jsonl to .tadu/history-index.jsonl; two that differ are a conflict.

    `todo` is the folder the backlog is in now: one in todo/ brings its own index to .tadu/.
    """
    old, new = root / ROOT_HISTORY_INDEX, todo / HISTORY_INDEX
    if not old.is_file():
        return BacklogMove()
    if not new.exists():
        return BacklogMove(renames=((old, root / TODO_DIR / HISTORY_INDEX),))
    if old.read_bytes() == new.read_bytes():
        return BacklogMove(drops=(old,))
    return BacklogMove(conflicts=(f"{old} and {new} differ; merge them into {new}",))
