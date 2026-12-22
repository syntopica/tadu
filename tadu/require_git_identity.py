"""Check, before anything is written, that a link commit can be made."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def require_git_identity(root: Path) -> None:
    """HistoryError unless git has both an author and a committer in `root`."""
    for variable in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        try:
            run_git(root, ("var", variable), env=FETCHED_ENV)
        except HistoryError as error:
            msg = "no git identity in the workspace's repository: set user.name and user.email"
            raise HistoryError(msg) from error
