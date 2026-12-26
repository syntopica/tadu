"""Whether a commit is part of the history of another."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path

_COMMIT = re.compile(r"[0-9a-f]{40,64}")


def is_ancestor_commit(top: Path, commit: str, later: str) -> bool:
    """True when `later` descends from `commit`; False for anything else, a pruned commit included."""
    if not _COMMIT.fullmatch(commit):
        return False
    try:
        run_git(top, ("merge-base", "--is-ancestor", commit, later))
    except HistoryError:
        return False
    return True
