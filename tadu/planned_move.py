"""What a move writes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.task_file import TaskFile


@dataclass(frozen=True)
class PlannedMove:
    """The open file that leaves, its closed record, and the task the other backlog gets.

    `copy` is that task's file, and `recorded` the closed record's, when a move that stopped
    halfway already wrote it.
    """

    opened: TaskFile
    record: dict[str, object]
    task: dict[str, object]
    copy: TaskFile | None
    recorded: TaskFile | None = None
