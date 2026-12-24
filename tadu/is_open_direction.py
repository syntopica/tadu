"""Tell whether a task is an open direction."""

from __future__ import annotations

from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str
from tadu.task_strings import task_strings


def is_open_direction(task: dict[str, object]) -> bool:
    """True for an open task labelled `direction`, unless it is paused with kind `later`."""
    return (
        "direction" in task_strings(task, "labels")
        and task_str(task, "state") in OPEN_TASK_STATES
        and task_str(task, "kind") != "later"
    )
