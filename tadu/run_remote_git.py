"""Run one git command that may talk to a remote."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from tadu.git_environment import git_environment
from tadu.history_error import HistoryError
from tadu.program_error import ProgramError
from tadu.run_program import run_program

if TYPE_CHECKING:
    from pathlib import Path


# a push passes on all its hooks print, such as a test run; the default is meant for providers
_OUTPUT_LIMIT = 64 * 1_048_576


def run_remote_git(root: Path, args: tuple[str, ...], *, seconds: float = 60) -> str:
    """Git's standard output for `args` in `root`, with nobody there to answer it.

    HistoryError as `run_git` raises it, and when git runs out of time.
    """
    # writes: nothing; shutil.which only looks git up on PATH
    git = shutil.which("git")
    if git is None:
        msg = "git is not installed"
        raise HistoryError(msg)
    # no GIT_SSH_COMMAND: it would override the user's core.sshCommand
    env = git_environment(silent=True)
    try:
        done = run_program((git, *args), root, seconds=seconds, limit=_OUTPUT_LIMIT, env=env)
    except ProgramError as error:
        raise HistoryError(str(error)) from error
    if done.code:
        said = done.err.decode(errors="replace").strip().splitlines()
        msg = said[0].removeprefix("fatal: ") if said else f"git {args[0]} failed"
        raise HistoryError(msg)
    return done.out.decode(errors="replace")
