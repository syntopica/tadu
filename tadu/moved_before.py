"""Whether an earlier move already took a task to a backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.moved_copy import moved_copy
from tadu.read_named_task import read_named_task
from tadu.stable_task_id import stable_task_id
from tadu.task_paths import task_paths

if TYPE_CHECKING:
    from pathlib import Path


def moved_before(source: Path, target: Path, key: str) -> bool:
    """True when the task has only its closed file, that says it moved, and is in `target`."""
    paths = task_paths(source, key)
    if len(paths) != 1:
        return False
    task = read_named_task(paths[0]).task
    new_id = stable_task_id("move", str(task["id"]))
    return "moved_to" in task and moved_copy(target, new_id) is not None
