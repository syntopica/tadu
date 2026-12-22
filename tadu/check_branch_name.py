"""Check that a text can name a branch."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def check_branch_name(root: Path, branch: str) -> None:
    """HistoryError unless git takes `branch` as a branch name that no command reads as an option."""
    msg = f"{branch!r} is not a branch name"
    # check-ref-format takes a leading "-"
    if branch.startswith("-"):
        raise HistoryError(msg)
    try:
        run_git(root, ("check-ref-format", f"refs/heads/{branch}"))
    except HistoryError:
        raise HistoryError(msg) from None
