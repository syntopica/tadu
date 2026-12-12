"""The root of the git checkout that holds a path."""

from __future__ import annotations

from pathlib import Path

from tadu.history_error import HistoryError
from tadu.run_git import run_git


def checkout_top(path: Path) -> Path | None:
    """The checkout root above `path`, or None outside a git repository."""
    try:
        return Path(run_git(path, ("rev-parse", "--show-toplevel")).strip())
    except HistoryError:
        return None
