"""Decide what a move of one or more tasks writes, or why it cannot run."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.plan_move import plan_move
from tadu.task_command_error import TaskCommandError
from tadu.waiting_refusal import waiting_refusal

if TYPE_CHECKING:
    import argparse

    from tadu.move_group import MoveGroup
    from tadu.planned_move import PlannedMove


def plan_moves(group: MoveGroup, args: argparse.Namespace, day: str) -> tuple[PlannedMove, ...]:
    """The move of every task of the group; TaskCommandError when any of them is refused."""
    refusal = waiting_refusal(group)
    if refusal:
        raise TaskCommandError(refusal)
    return tuple(plan_move(group, task_id, args, day) for task_id in group.found)
