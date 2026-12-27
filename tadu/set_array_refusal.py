"""Why tadu set does not take the changes it was given as they are written."""

from __future__ import annotations

from tadu.apply_task_change import CHANGE_PATTERN
from tadu.json_list_refusal import json_list_refusal


def set_array_refusal(changes: list[str]) -> str | None:
    """The refusal of the first JSON array given to a list; a note of `mark` is never one."""
    found = (CHANGE_PATTERN.match(change) for change in changes)
    said = (json_list_refusal(*match.groups()) for match in found if match)
    return next((text for text in said if text), None)
