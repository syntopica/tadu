"""Say when an agent made a direction, which only a person declares."""

from __future__ import annotations

from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str
from tadu.task_strings import task_strings


def agent_direction_problem(task: dict[str, object]) -> str | None:
    """Why an open task labelled `direction` may not be one, or None; a closed one is not judged."""
    author = task_str(task, "created_by") or ""
    if (
        "direction" in task_strings(task, "labels")
        and task_str(task, "state") in OPEN_TASK_STATES
        and author.startswith("agent:")
    ):
        return f"direction made by {author}: only a person declares a direction"
    return None
