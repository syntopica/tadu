"""Decide whether .tadu/ can take a backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_ignores import git_ignores
from tadu.taken_folder_refusal import taken_folder_refusal
from tadu.todo_layout import TODO_DIR
from tadu.unmerged_refusal import unmerged_refusal

if TYPE_CHECKING:
    from pathlib import Path


def new_folder_refusal(root: Path, before: str) -> str | None:
    """Why the backlog whose tasks git sees at `before` cannot go to .tadu/, or None.

    A folder of something else is there, one of the two is a link, a merge is unfinished, or
    git ignores one place and not the other: tasks would leave the repository, or enter it.
    """
    refusal = taken_folder_refusal(root) or unmerged_refusal(root)
    if refusal:
        return refusal
    ignored = git_ignores(root, before)
    if ignored != git_ignores(root, f"{TODO_DIR}/open/t-new.json"):
        one, other = (before, TODO_DIR) if ignored else (TODO_DIR, before)
        return f"git ignores {one} but not {other}; make .gitignore treat both alike first"
    return None
