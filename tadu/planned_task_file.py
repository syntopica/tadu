"""A task that is about to be written, as the file it will be."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_task_text import canonical_task_text
from tadu.task_file import TaskFile
from tadu.task_location import task_location
from tadu.without_empty_values import without_empty_values

if TYPE_CHECKING:
    from pathlib import Path


def planned_task_file(todo: Path, task: dict[str, object]) -> TaskFile:
    """The task without its empty values, at the path and with the text the writer gives it."""
    cleaned = without_empty_values(task)
    return TaskFile(
        task_location(todo, cleaned), canonical_task_text(cleaned), cleaned, writable=True
    )
