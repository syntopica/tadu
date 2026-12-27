"""Find the tasks of a move that their source link would not recognise."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_strings import task_strings

if TYPE_CHECKING:
    from tadu.link_move import LinkMove
    from tadu.move_group import MoveGroup


def unmarked_link_tasks(group: MoveGroup, move: LinkMove) -> list[str]:
    """The ids that an active link names with a mark the task here does not carry.

    `tadu settle` refuses a task without the mark of its link, so moving it would break the link.
    """
    return [
        linked.task
        for link in move.links
        if link.released is None
        for linked in link.tasks
        if linked.repository == move.repository
        and linked.task in move.new_ids
        and linked.mark is not None
        and linked.mark not in task_strings(group.found[linked.task][0].task, "links")
    ]
