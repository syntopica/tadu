"""Move a backlog to .tadu/ as planned."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import LEGACY_TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_move import BacklogMove


def apply_backlog_move(root: Path, plan: BacklogMove) -> None:
    """Rename, then remove what .tadu/ already holds, then the folders this leaves empty.

    The folder goes in one rename, with its untracked files. Each step leaves a backlog
    `tadu migrate` can plan again, so a run that stopped is finished by the next one.
    """
    for source, target in plan.renames:
        # writes: a folder of .tadu/ for the file that goes in it
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_dir():
            # writes: an empty folder the plan lets pass, which Windows renames nothing onto
            target.rmdir()
        # writes: a backlog file or folder to its place in .tadu/, which the plan found free
        source.rename(target)
    for path in plan.drops:
        # writes: a copy of what .tadu/ holds
        path.unlink()
    legacy = root / LEGACY_TODO_DIR
    folders = sorted((path for path in legacy.rglob("*") if path.is_dir()), reverse=True)
    for folder in (*folders, legacy):
        if folder.is_dir() and not any(folder.iterdir()):
            # writes: a folder of todo/ that is empty
            folder.rmdir()
