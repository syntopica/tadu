"""Leave out the keys of the format that hold nothing."""

from __future__ import annotations

from tadu.empty_values import EMPTY_VALUES
from tadu.task_field_kinds import TASK_LINE_KEYS
from tadu.task_key_order import TASK_KEY_ORDER
from tadu.trim_blank_lines import trim_blank_lines


def without_empty_values(task: dict[str, object]) -> dict[str, object]:
    """The task as the writer stores it: line lists trimmed, then empty values left out.

    A key tadu does not know, `x-` ones included, is somebody else's: it stays, empty or not.
    """
    trimmed = {
        key: trim_blank_lines(value) if key in TASK_LINE_KEYS and isinstance(value, list) else value
        for key, value in task.items()
    }
    return {
        key: value
        for key, value in trimmed.items()
        if key not in TASK_KEY_ORDER or value not in EMPTY_VALUES
    }
