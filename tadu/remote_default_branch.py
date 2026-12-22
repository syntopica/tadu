"""Ask the remote which branch is its default."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_remote_git import run_remote_git

if TYPE_CHECKING:
    from pathlib import Path

_REF = "ref: refs/heads/"
_HEAD = "\tHEAD"


def remote_default_branch(root: Path) -> str:
    """The branch origin's HEAD points at now; HistoryError when it names none.

    Asked every time: a clone's origin/HEAD does not follow the remote's.
    """
    for line in run_remote_git(root, ("ls-remote", "--symref", "origin", "HEAD")).splitlines():
        if line.startswith(_REF) and line.endswith(_HEAD):
            return line.removeprefix(_REF).removesuffix(_HEAD)
    msg = "origin names no default branch"
    raise HistoryError(msg)
