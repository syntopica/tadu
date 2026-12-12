"""Whether a checkout has no usable history."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_checkout import git_checkout
from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def history_unavailable(top: Path) -> bool:
    """True when the clone is shallow or `HEAD` has no commit; HistoryError when git cannot place the checkout."""
    if git_checkout(top)[1]:
        return True
    try:
        run_git(top, ("rev-parse", "--verify", "--quiet", "HEAD"))
    except HistoryError:
        return True
    return False
