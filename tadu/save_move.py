"""Write a planned move to both backlogs, or only say what would change."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.save_task import save_task

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.planned_move import PlannedMove


def save_move(source: Path, target: Path, move: PlannedMove, *, write: bool) -> tuple[Path, str]:
    """The moved task's file and the closed record's; TaskCommandError when either is invalid.

    Both are checked before the first write. The copy is written before the open task goes, so
    a stop in between leaves the task twice and never loses it.
    """
    closed = save_task(source, move.record, move.opened, write=False)
    if move.copy is None:
        moved = target.parent / save_task(target, move.task, None, write=write)
    else:
        moved = move.copy.path
    if write:
        save_task(source, move.record, move.opened, write=True)
    return moved, closed
