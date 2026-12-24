"""Which keys and states `tadu set` leaves alone."""

from __future__ import annotations

from tadu.task_field_kinds import TASK_MANAGED_KEYS
from tadu.task_key_order import TASK_KEY_ORDER
from tadu.task_state_refusal import task_state_refusal


def task_key_refusal(key: str, value: str) -> str | None:
    """Why the key cannot be set to the value, or None when it can."""
    if key in TASK_MANAGED_KEYS:
        return f"{key}: set by tadu itself"
    if key not in TASK_KEY_ORDER and not key.startswith("x-"):
        return f"{key}: not a task key"
    return task_state_refusal(value) if key == "state" else None
