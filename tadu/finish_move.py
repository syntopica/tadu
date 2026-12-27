"""Finish a move that stopped before deleting the open task."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.changed_since_close import changed_since_close
from tadu.planned_move import PlannedMove
from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    from tadu.task_file import TaskFile

# what moved_away_task writes; an open copy with other evidence was edited since
MOVE_KEYS = frozenset({"state", "closed", "resolution", "moved_to"})


def finish_move(
    opened: TaskFile, recorded: TaskFile, copy: TaskFile | None, new_id: str
) -> PlannedMove:
    """The move that keeps the closed record as it is; TaskCommandError when it is not safe.

    The moved task may have changed since: its own backlog is where it is worked on now.
    """
    if copy is None:
        msg = f"{recorded.path} says it was moved, but {new_id} is not in --to; give its repository"
        raise TaskCommandError(msg)
    changed = changed_since_close(opened.task, recorded.task, MOVE_KEYS)
    if changed:
        msg = (
            f"{recorded.path} is the closed copy of a move that stopped halfway, and the open copy "
            f"differs from it in {', '.join(changed)}; merge them by hand, then delete the open one"
        )
        raise TaskCommandError(msg)
    return PlannedMove(opened, recorded.task, copy.task, copy, recorded)
