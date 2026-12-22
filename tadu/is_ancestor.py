"""Ask git whether one commit is part of another's history."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_process import git_process
from tadu.history_error import HistoryError

if TYPE_CHECKING:
    from pathlib import Path


def is_ancestor(root: Path, commit: str, tip: str) -> bool:
    """Whether `tip` contains `commit`; HistoryError when git cannot tell."""
    args = ("merge-base", "--is-ancestor", commit, tip)
    with git_process(root, args, env=FETCHED_ENV) as process:
        err = process.communicate()[1]
    # 0 is yes and 1 is no; anything else is no answer
    if process.returncode not in (0, 1):
        said = err.decode(errors="replace").strip().splitlines()
        msg = said[0].removeprefix("fatal: ") if said else "git merge-base failed"
        raise HistoryError(msg)
    return process.returncode == 0
