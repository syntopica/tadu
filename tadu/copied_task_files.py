"""Find the tasks a backlog has more than one file of."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from tadu.task_file_paths import task_file_paths
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR

if TYPE_CHECKING:
    from pathlib import Path


def copied_task_files(todo: Path) -> frozenset[str]:
    """The file names found in more than one folder of open/, closed/ and archive/."""
    counts = Counter(
        path.name  # path-name: the file name is the task id, unique within one backlog
        for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
        for path in task_file_paths(todo / folder)
    )
    return frozenset(name for name, count in counts.items() if count > 1)
