"""Findings about one task that need the other tasks of its backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.auto_ready_findings import auto_ready_findings
from tadu.direction_findings import direction_findings
from tadu.task_blocking_findings import task_blocking_findings
from tadu.task_reference_findings import task_reference_findings

if TYPE_CHECKING:
    from tadu.finding import Finding
    from tadu.task_file import TaskFile


def task_relation_findings(file: TaskFile, by_id: dict[str, TaskFile]) -> tuple[Finding, ...]:
    """Its relation targets, what blocks it and its label conventions."""
    return (
        *task_reference_findings(file, by_id),
        *task_blocking_findings(file, by_id),
        *direction_findings(file),
        *auto_ready_findings(file, by_id),
    )
