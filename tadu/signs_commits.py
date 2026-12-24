"""Whether the person signs the commits of a repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def signs_commits(root: Path) -> bool:
    """Git's `commit.gpgSign` there, which `git commit` follows and `git commit-tree` does not."""
    try:
        return run_git(root, ("config", "--bool", "commit.gpgSign")).strip() == "true"
    except HistoryError:  # not set, or no value git takes for a yes
        return False
