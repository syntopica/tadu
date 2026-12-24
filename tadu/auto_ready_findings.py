"""Findings about a task labelled `auto-ready`."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.is_open_direction import is_open_direction
from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str
from tadu.task_strings import task_strings

if TYPE_CHECKING:
    from tadu.task_file import TaskFile

# shortcut: fences are not tracked, so a command alone in a fenced block does not count
COMMAND = re.compile(r"`[^`]*[^`\s][^`]*`")


def auto_ready_findings(file: TaskFile, by_id: dict[str, TaskFile]) -> tuple[Finding, ...]:
    """J026 for an open auto-ready task outside an open direction or without a command to check it.

    A parent that is not in the backlog is left to J012.
    """
    task = file.task
    if (
        "auto-ready" not in task_strings(task, "labels")
        or task_str(task, "state") not in OPEN_TASK_STATES
    ):
        return ()
    parent = task_str(task, "parent")
    reasons = []
    if parent is None:
        reasons.append("it has no parent")
    elif parent in by_id and not is_open_direction(by_id[parent].task):
        reasons.append("its parent is not an open direction")
    if not any(COMMAND.search(line) for line in task_strings(task, "done_when")):
        reasons.append("done_when has no backticked command")
    if not reasons:
        return ()
    message = "auto-ready but " + "; ".join(reasons)
    return (Finding("J026", "warning", str(file.path), 0, message),)
