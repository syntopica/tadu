"""Refuse to reopen a task whose closing keys cannot become lines of its notes."""

from __future__ import annotations

from tadu.reopen_note import CLOSING_TEXTS
from tadu.task_command_error import TaskCommandError


def check_closing_texts(closed: dict[str, object]) -> None:
    """TaskCommandError for the first closing key that holds something other than text."""
    for key in ("closed", *(name for name, _ in CLOSING_TEXTS)):
        if key in closed and not isinstance(closed[key], str):
            msg = (
                f"{key} holds something other than text, which reopening would drop; "
                "correct the file first (see tadu doctor)"
            )
            raise TaskCommandError(msg)
