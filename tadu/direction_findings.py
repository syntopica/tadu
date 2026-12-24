"""Findings about a task labelled `direction`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str
from tadu.task_strings import task_strings

if TYPE_CHECKING:
    from tadu.task_file import TaskFile


def direction_findings(file: TaskFile) -> tuple[Finding, ...]:
    """An open direction an agent made (J024) or without done_when (J025).

    A closed task cannot be corrected, so it is not judged.
    """
    task, path = file.task, str(file.path)
    if (
        "direction" not in task_strings(task, "labels")
        or task_str(task, "state") not in OPEN_TASK_STATES
    ):
        return ()
    findings = []
    author = task_str(task, "created_by") or ""
    if author.startswith("agent:"):
        message = f"direction made by {author}: only a person declares a direction"
        findings.append(Finding("J024", "error", path, 0, message))
    if not task_strings(task, "done_when"):
        findings.append(Finding("J025", "warning", path, 0, "direction has no done_when"))
    return tuple(findings)
