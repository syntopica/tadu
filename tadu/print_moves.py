"""Say what a move did, or would do."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.print_new_task_findings import print_new_task_findings
from tadu.short_task_id import short_task_id

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.move_group import MoveGroup
    from tadu.planned_move import PlannedMove


def print_moves(
    group: MoveGroup, saved: list[tuple[PlannedMove, tuple[Path, str]]], today: date, *, write: bool
) -> None:
    """Two lines per task, then on stderr what doctor will report because of the move."""
    for move, (moved, closed) in saved:
        verb = "moved" if write else "would move"
        if move.copy:
            verb = f"{'finished' if write else 'would finish'} the stopped move of"
        name = short_task_id(group.source, str(move.opened.task["id"]))
        print(f"tadu move: {verb} {name} -> {moved}\n  closed here: {closed}")
    if not write:
        print("(dry run: add --write)")
    planned = [move.task for move, _ in saved]
    for move, _ in saved:
        if move.copy is None:
            print_new_task_findings("move", group.target, (None, move.task, *planned), today)
        print_new_task_findings("move", group.source, (move.opened, move.record), today)
