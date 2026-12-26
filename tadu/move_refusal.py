"""Say why a task cannot leave its backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.short_task_ids import short_task_ids
from tadu.task_problems import task_problems
from tadu.task_relations import task_relations
from tadu.vocabulary_refusal import vocabulary_refusal
from tadu.without_empty_values import without_empty_values

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup


def move_refusal(
    group: MoveGroup, task: dict[str, object], moved: dict[str, object], *, drop: bool
) -> str | None:
    """What is wrong with the task leaving as `moved`, and how to solve it; None when nothing is.

    Relations hold only inside one backlog, so one to a task that stays is refused unless
    `drop` leaves it out.
    """
    short = short_task_ids(group.source)
    name = short[str(task["id"])]
    held = ", ".join(
        f"{key} {short.get(target, target)}"
        for key, target in task_relations(task)
        if target not in group.new_ids
    )
    if held and not drop:
        return (
            f"{name} has {held}: a relation cannot leave the repository; move those tasks with it, "
            "remove the relation with tadu set, or give --drop-relations"
        )
    wrong = vocabulary_refusal(group.target, moved) or "; ".join(
        task_problems(without_empty_values(moved))
    )
    return f"{name}: {wrong}" if wrong else None
