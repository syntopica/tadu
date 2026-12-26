"""Decide what the move of one task writes, or why it cannot run."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_task_text import canonical_task_text
from tadu.finish_move import finish_move
from tadu.move_refusal import move_refusal
from tadu.moved_away_task import moved_away_task
from tadu.moved_copy import moved_copy
from tadu.moved_relations import moved_relations
from tadu.planned_move import PlannedMove
from tadu.stopped_move_refusal import stopped_move_refusal
from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    import argparse

    from tadu.move_group import MoveGroup

RENAMED = ("category", "type", "milestone")


def plan_move(group: MoveGroup, task_id: str, args: argparse.Namespace, day: str) -> PlannedMove:
    """The move of one task of the group; TaskCommandError when it is refused.

    The new id is derived from the old one, so a second run knows the copy a stopped move
    wrote: it finishes that move, or refuses when the copy is not what it would write.
    """
    opened, recorded = group.found[task_id]
    new_id = group.new_ids[task_id]
    copy = moved_copy(group.target, new_id)
    if recorded is not None:
        return finish_move(opened, recorded, copy, new_id)
    # keys: three different option names
    given = {key: getattr(args, key) for key in RENAMED if getattr(args, key) is not None}
    task = {**opened.task, **moved_relations(opened.task, group.new_ids), **given, "id": new_id}
    refusal = move_refusal(
        group, opened.task, task, drop=args.drop_relations
    ) or stopped_move_refusal(group, task_id)
    if refusal:
        raise TaskCommandError(refusal)
    if copy is not None and canonical_task_text(copy.task) != canonical_task_text(task):
        msg = (
            f"{copy.path} is the copy of a move that stopped halfway, and it differs from the open "
            "task: give the options of that move, or merge the two by hand and delete the copy"
        )
        raise TaskCommandError(msg)
    return PlannedMove(opened, moved_away_task(opened.task, new_id, args.label, day), task, copy)
