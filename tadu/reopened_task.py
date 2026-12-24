"""Build the task a reopen writes."""

from __future__ import annotations

from tadu.reopen_note import reopen_note
from tadu.task_field_kinds import TASK_CLOSING_KEYS
from tadu.task_strings import task_strings


def reopened_task(closed: dict[str, object], reason: str, day: str) -> dict[str, object]:
    """The closed task as pending: its closing keys and evidence move into its notes.

    Everything else stays, `started` and the assignees included.
    """
    kept = {
        key: value for key, value in closed.items() if key not in (*TASK_CLOSING_KEYS, "evidence")
    }
    notes = task_strings(closed, "notes")
    gap = ("",) if notes else ()
    return {**kept, "state": "pending", "notes": [*notes, *gap, *reopen_note(closed, reason, day)]}
