"""Say which tasks that stay hold a move back."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.load_task_files import load_task_files
from tadu.short_task_ids import short_task_ids
from tadu.task_relations import task_relations
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup

HOLDING = ("blocked_by", "parent")


def waiting_refusal(group: MoveGroup) -> str | None:
    """The open tasks that stay and wait on, or belong to, one that leaves; None without any.

    An open task that cannot be read may be one of them. A task whose move already closed it here holds nothing: that move only has to finish.
    """
    leaving = {task_id for task_id, (_, recorded) in group.found.items() if recorded is None}
    short = short_task_ids(group.source)
    files, unreadable = load_task_files(group.source, (OPEN_DIR,))
    if unreadable:
        path, reason = unreadable[0]
        return f"{path}: {reason}; repair it first, as it may wait on a task that leaves"
    waiting = [
        # path-name: the file stem is the task id
        (target, f"{short[file.path.stem]} ({key})")
        for file in files
        for key, target in task_relations(file.task)
        if key in HOLDING and target in leaving and file.task["id"] not in group.found
    ]
    if not waiting:
        return None
    named = "; ".join(
        f"open tasks name {short[task_id]}: "
        + ", ".join(said for target, said in waiting if target == task_id)
        for task_id in sorted({target for target, _ in waiting})
    )
    return f"{named}; change them with tadu set first, or move them too"
