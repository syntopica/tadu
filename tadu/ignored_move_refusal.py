"""Decide whether git treats each file of a move the same in both places."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_ignored_paths import git_ignored_paths
from tadu.moved_files import moved_files

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_move import BacklogMove

SHOWN = 3


def ignored_move_refusal(root: Path, plan: BacklogMove) -> str | None:
    """Why the move would publish a file git ignores, or hide one it does not. Or None."""
    pairs = [
        (source.relative_to(root).as_posix(), target.relative_to(root).as_posix())
        for source, target in moved_files(plan)
    ]
    ignored = git_ignored_paths(root, [path for pair in pairs for path in pair])
    changed = [pair for pair in pairs if (pair[0] in ignored) != (pair[1] in ignored)]
    if not changed:
        return None
    named = ", ".join(f"{source} and {target}" for source, target in changed[:SHOWN])
    more = f" and {len(changed) - SHOWN} more" if len(changed) > SHOWN else ""
    return f"git ignores only one of {named}{more}; make .gitignore treat both alike first"
