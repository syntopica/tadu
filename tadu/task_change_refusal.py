"""Why tadu set cannot make a change to a task."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.task_key_refusal import task_key_refusal
from tadu.task_states import OPEN_TASK_STATES

if TYPE_CHECKING:
    from pathlib import Path


def task_change_refusal(todo: Path, task: dict[str, object], key: str, value: str) -> str | None:
    """The reason the key cannot take the value, or a closed task a new state; None when it can."""
    refusal = task_key_refusal(key, value)
    if refusal is None and key == "state" and task.get("state") not in OPEN_TASK_STATES:
        return closed_task_refusal(todo, task)
    return refusal
