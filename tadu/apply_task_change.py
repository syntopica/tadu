"""Apply one `key=value`, `key+=value`, `key-=value` or `key=` change to a task."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.held_strings import held_strings
from tadu.held_task_ids import held_task_ids
from tadu.is_short_number import is_short_number
from tadu.json_list_refusal import json_list_refusal
from tadu.resolve_task_ids import resolve_task_ids
from tadu.task_change_refusal import task_change_refusal
from tadu.task_command_error import TaskCommandError
from tadu.task_field_kinds import (
    TASK_ID_KEYS,
    TASK_ID_LIST_KEYS,
    TASK_LINE_KEYS,
    TASK_LIST_KEYS,
)

if TYPE_CHECKING:
    from pathlib import Path

CHANGE_PATTERN = re.compile(r"^([a-z_][a-z0-9_-]*?)(\+=|-=|=)(.*)$", re.DOTALL)


def apply_task_change(task: dict[str, object], change: str, todo: Path) -> dict[str, object]:
    """The task with the change applied; TaskCommandError for a change tadu set does not allow.

    Lists take comma-separated values, except the Markdown line fields (notes, done_when,
    evidence), where the value is one line. Relation values may be unique id prefixes.
    """
    match = CHANGE_PATTERN.match(change)
    if match is None:
        msg = f"{change!r}: write key=value, key+=value, key-=value or key="
        raise TaskCommandError(msg)
    key, operation, value = match.groups()
    refusal = task_change_refusal(todo, task, key, value) or json_list_refusal(
        key, operation, value
    )
    if refusal:
        raise TaskCommandError(refusal)
    if key not in TASK_LIST_KEYS:
        if operation != "=":
            msg = f"{key} is not a list: use {key}=value"
            raise TaskCommandError(msg)
        if not value:
            return {name: held for name, held in task.items() if name != key}
        single = resolve_task_ids(todo, [value])[0] if key in TASK_ID_KEYS else value
        return {
            **task,
            key: int(single) if key == "estimate" and is_short_number(single) else single,
        }
    parts = [value] if key in TASK_LINE_KEYS else [p.strip() for p in value.split(",") if p.strip()]
    current = [] if operation == "=" else list(held_strings(task, key))
    held = current if operation == "-=" else []
    items = held_task_ids(todo, parts, held) if key in TASK_ID_LIST_KEYS else parts
    if operation == "+=":
        items = current + [item for item in items if key in TASK_LINE_KEYS or item not in current]
    elif operation == "-=":
        items = [item for item in current if item not in items]
    return {**task, key: items}
