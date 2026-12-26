"""The tasks one move takes together."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


@dataclass(frozen=True)
class MoveGroup:
    """Both todo folders, the tasks by id, and the id each task has in the other backlog.

    `found` holds the open file of each task, and the closed one when a move stopped before
    deleting the open one. `new_ids` also has the tasks they relate to that were moved there
    before.
    """

    source: Path
    target: Path
    found: dict[str, tuple[TaskFile, TaskFile | None]]
    new_ids: dict[str, str]
