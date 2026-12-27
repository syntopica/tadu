"""Why tadu set cannot give a task a state."""

from __future__ import annotations

from tadu.closed_task_states import CLOSED_TASK_STATES
from tadu.task_states import OPEN_TASK_STATES


def task_state_refusal(value: str) -> str | None:
    """The reason, or None for a state an open task can have."""
    if value in OPEN_TASK_STATES:
        return None
    if value in CLOSED_TASK_STATES:
        return (
            "state: set cannot close a task; use tadu close --id ID with --evidence or --resolution"
        )
    return f"state: {value!r} is not one of {', '.join(OPEN_TASK_STATES)}"
