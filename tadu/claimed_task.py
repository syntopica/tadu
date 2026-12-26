"""Build the task a claim writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.claim_refusal import claim_refusal
from tadu.closed_task_refusal import closed_task_refusal
from tadu.held_strings import held_strings
from tadu.short_task_id import short_task_id
from tadu.task_command_error import TaskCommandError
from tadu.task_states import OPEN_TASK_STATES

if TYPE_CHECKING:
    import argparse
    from datetime import date
    from pathlib import Path

    from tadu.task_file import TaskFile


def claimed_task(
    todo: Path, old: TaskFile, args: argparse.Namespace, today: date
) -> dict[str, object]:
    """The task in progress for args.who, started today unless it already was.

    TaskCommandError when it may not be claimed; --force only overrides someone else's claim,
    never a blocked, deferred or closed task. With --force the claimer replaces the assignees.
    """
    if old.task.get("state") not in OPEN_TASK_STATES:
        raise TaskCommandError(closed_task_refusal(todo, old.task))
    refusal = claim_refusal(todo, old.task, args, today)
    if refusal:
        msg = (
            f"{short_task_id(todo, old.path.stem)}: {refusal}"  # path-name: the stem is the task id
        )
        raise TaskCommandError(msg)
    current = held_strings(old.task, "assignees")
    # keys: dict.fromkeys only removes duplicate person ids from a list
    team = [args.who] if args.force else list(dict.fromkeys((*current, args.who)))
    task = {**old.task, "state": "in_progress", "assignees": team}
    task.setdefault("started", today.isoformat())
    return task
