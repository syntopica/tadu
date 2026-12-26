"""Write planned moves to both backlogs, or only say what would change."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.forget_move_start import forget_move_start
from tadu.publish_link_move import publish_link_move
from tadu.save_move_start import save_move_start
from tadu.save_task import save_task

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.link_move import LinkMove
    from tadu.move_group import MoveGroup
    from tadu.planned_move import PlannedMove


def save_moves(
    group: MoveGroup, moves: tuple[PlannedMove, ...], links: LinkMove | None, *, write: bool
) -> list[tuple[Path, str]]:
    """Each moved task's file and its closed record's; TaskCommandError when one is invalid.

    All are checked before the first write. Every copy is written, and the link of an adopted
    source published, before the first open task goes, so a stop in between leaves tasks twice
    and never loses one.
    """
    source, root = group.source, group.target.parent
    saved = [
        (
            move.copy.path
            if move.copy
            else root / save_task(group.target, move.task, None, write=False),
            save_task(source, move.record, move.opened, write=False),
        )
        for move in moves
    ]
    if write:
        save_move_start(group)
        for move in moves:
            if move.copy is None:
                save_task(group.target, move.task, None, write=True)
        if links is not None:
            publish_link_move(links)
        for move in moves:
            save_task(source, move.record, move.opened, write=True)
        forget_move_start(group)
    return saved
