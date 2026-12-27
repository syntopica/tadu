"""Decide whether a repository can be migrated to a task backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.ignored_move_refusal import ignored_move_refusal
from tadu.is_task_backlog import is_task_backlog
from tadu.migration_probes import migration_probes
from tadu.new_folder_refusal import new_folder_refusal
from tadu.staging_refusal import staging_refusal
from tadu.stopped_close_refusal import stopped_close_refusal

if TYPE_CHECKING:
    from pathlib import Path


def migration_refusal(root: Path) -> str | None:
    """Why root cannot be migrated, or None.

    It already is a task backlog, there is no TODO.md, .tadu/ cannot take it, the staging
    folder holds something else, or a close stopped halfway and left an item both open and closed.
    """
    if is_task_backlog(root):
        return "already a task backlog"
    if not (root / "TODO.md").is_file():
        return "no TODO.md"
    return (
        new_folder_refusal(root, "TODO.md")
        or ignored_move_refusal(root, migration_probes(root))
        or staging_refusal(root)
        or stopped_close_refusal(root)
    )
