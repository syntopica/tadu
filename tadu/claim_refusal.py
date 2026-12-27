"""Decide whether a task may be claimed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_open_direction import is_open_direction
from tadu.named_tasks import named_tasks
from tadu.task_str import task_str
from tadu.task_strings import task_strings
from tadu.waiting_on import waiting_on

if TYPE_CHECKING:
    import argparse
    from datetime import date
    from pathlib import Path


def claim_refusal(
    todo: Path, task: dict[str, object], args: argparse.Namespace, today: date
) -> str | None:
    """Why args.who may not take the task now, or None.

    Blocked (by state or by an open blocked_by task), deferred, or in progress by someone else;
    --force allows only the last one. An agent never takes a direction. A TODO.md item is asked
    about as the task it reads as (see markdown_claim).
    """
    state = task_str(task, "state")
    waiting = waiting_on(todo, task)
    blocker = task_str(task, "blocker")
    deferred = task_str(task, "defer_until")
    others = [person for person in task_strings(task, "assignees") if person != args.who]
    reasons = (
        (
            args.who.startswith("agent:") and is_open_direction(task),
            "it is a direction, a goal a person set; claim one of the tasks under it",
        ),
        (
            bool(waiting) and not blocker,
            f"it waits on {named_tasks(todo, waiting)}, not closed yet",
        ),
        (
            state == "blocked" or bool(waiting),
            f"it is blocked{f': {blocker}' if blocker else ''}; mark it pending once that is solved",
        ),
        (
            bool(deferred) and str(deferred) > today.isoformat(),
            f"it is deferred until {deferred}; change that day to start it now",
        ),
        (
            state == "in_progress" and bool(others) and not args.force,
            f"it is in progress by {', '.join(others)} (use --force to take it over)",
        ),
    )
    return next((reason for applies, reason in reasons if applies), None)
