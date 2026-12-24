"""Who creates a task."""

from __future__ import annotations

import os

from tadu.check_task_actor import check_task_actor
from tadu.task_command_error import TaskCommandError


def task_creator(given: str | None) -> str | None:
    """--created-by, else $TADU_ACTOR; TaskCommandError naming the variable when it is not valid."""
    if given:
        return given
    actor = os.environ.get("TADU_ACTOR")
    problem = check_task_actor(actor) if actor else None
    if problem:
        msg = f"$TADU_ACTOR {actor!r} {problem}"
        raise TaskCommandError(msg)
    return actor
