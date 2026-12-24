"""Read a list of text a command is about to add to or rewrite."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    from collections.abc import Mapping


def held_strings(task: Mapping[str, object], key: str) -> tuple[str, ...]:
    """The value's lines, none when it is missing; TaskCommandError when it is anything else.

    task_strings leaves out what is not text, and writing its answer back would delete that.
    """
    value = task.get(key)
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        msg = (
            f"{key} holds something other than a list of text, which this change would drop; "
            "correct the file first (see tadu doctor)"
        )
        raise TaskCommandError(msg)
    return tuple(value)
