"""Plan the move of a task backlog from todo/ to .tadu/."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_move import BacklogMove
from tadu.plan_index_move import plan_index_move
from tadu.plan_late_config import plan_late_config
from tadu.plan_late_tasks import plan_late_tasks
from tadu.todo_folder import todo_folder
from tadu.todo_layout import LEGACY_TODO_DIR, TODO_CONFIG, TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def plan_backlog_move(root: Path) -> BacklogMove:
    """The whole folder when the backlog is in todo/, or what is left there and at the root.

    Empty for a repository with no task backlog, whose todo/ is something else.
    """
    todo, legacy = root / TODO_DIR, root / LEGACY_TODO_DIR
    if todo_folder(root) == legacy:
        return BacklogMove(renames=((legacy, todo),)) + plan_index_move(root, legacy)
    if not (todo / TODO_CONFIG).is_file():
        return BacklogMove()
    return (
        plan_late_tasks(legacy, todo)
        + plan_late_config(legacy / TODO_CONFIG, todo / TODO_CONFIG)
        + plan_index_move(root, todo)
    )
