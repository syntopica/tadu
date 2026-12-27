"""Write the task backlog a migration makes into its staging folder."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from tadu.canonical_task_text import canonical_task_text
from tadu.flush_folder import flush_folder
from tadu.leftover_patterns import MIGRATION_STAGING
from tadu.task_location import task_location
from tadu.todo_layout import TODO_CONFIG

if TYPE_CHECKING:
    from pathlib import Path


def stage_task_backlog(root: Path, tasks: tuple[dict[str, object], ...], config: str) -> Path:
    """The folder with tadu.json and every task file, flushed to disk; one rename makes it .tadu/."""
    staging = root / MIGRATION_STAGING
    # writes: the staging folder an interrupted run left, which only a migration makes
    shutil.rmtree(staging, ignore_errors=True)
    # writes: the staging folder, which nothing reads until it is renamed to .tadu/
    staging.mkdir()
    # writes: in the staging folder
    (staging / TODO_CONFIG).write_text(config, encoding="utf-8", newline="\n")
    for task in tasks:
        target = task_location(staging, task)
        # writes: in the staging folder
        target.parent.mkdir(exist_ok=True)
        # writes: in the staging folder
        target.write_text(canonical_task_text(task), encoding="utf-8", newline="\n")
    flush_folder(staging)  # then .tadu/ appears whole or not at all
    return staging
