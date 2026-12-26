"""Why tadu set does not take a JSON array as the value of a list field."""

from __future__ import annotations

from tadu.parse_json import parse_json
from tadu.task_field_kinds import TASK_LIST_KEYS


def json_list_refusal(key: str, operation: str, value: str) -> str | None:
    """The form that works, when the value is a JSON array that would be stored as plain text.

    `-=` may name such an entry, to take out one that is already stored.
    """
    if key not in TASK_LIST_KEYS or operation == "-=" or not value.lstrip().startswith("["):
        return None
    try:
        parse_json(value)
    except ValueError:
        return None
    return f'{key}: a JSON array is not split into entries; use "{key}=first" "{key}+=second"'
