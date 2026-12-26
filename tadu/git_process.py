"""Start git with its streams piped, for a caller that talks to it."""

from __future__ import annotations

import os
import shutil
import subprocess
from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.without_git_location import without_git_location

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# a partial clone fetches what it lacks while git reads: a server that sends nothing for a minute
# ends the command (HTTP only; ssh has its own ServerAliveInterval)
_STALLED = {"GIT_HTTP_LOW_SPEED_LIMIT": "1", "GIT_HTTP_LOW_SPEED_TIME": "60"}
# whatever the user's shell sets: messages in English, tadu's own pathspec signs read as such, and
# commits as they were made (`git replace` changes the history under the same HEAD)
_FIXED = {
    "LC_ALL": "C",
    "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_LITERAL_PATHSPECS": "0",
    "GIT_GLOB_PATHSPECS": "0",
    "GIT_NOGLOB_PATHSPECS": "0",
    "GIT_ICASE_PATHSPECS": "0",
}
# nobody can answer: no question on the terminal and no window from an askpass program
_SILENT = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "SSH_ASKPASS_REQUIRE": "never"}


def git_process(
    root: Path,
    args: tuple[str, ...],
    errors: int = subprocess.PIPE,
    *,
    env: Mapping[str, str] | None = None,
) -> subprocess.Popen[bytes]:
    """Git started in `root` with `args`, its standard input, output and error piped.

    Callers pass fixed arguments. Paths and object names go on standard input, and a text to
    search for is attached to its option (`-S<text>`), so nothing taken from files or the user
    can be read as an option. A process that runs on while tadu talks to it passes
    `errors=subprocess.DEVNULL`: what it says on standard error is never read, and a full pipe
    would stop it. Git may ask for a password only when tadu runs in a terminal: in a hook or
    `tadu mcp` nobody can answer. HistoryError without git, or when `root` is no directory git
    can start in.
    """
    # writes: nothing; shutil.which only looks git up on PATH
    git = shutil.which("git")
    if git is None:
        msg = "git is not installed"
        raise HistoryError(msg)
    pipe, argv = subprocess.PIPE, (git, *args)
    # argv is git's absolute path and fixed options; data is on stdin or attached to its option
    added = {**_STALLED, **without_git_location(os.environ), **(env or {}), **_FIXED}
    # descriptor 0, not sys.stdin: tadu mcp wraps that object and may leave it closed
    if not os.isatty(0):
        added |= _SILENT
    try:
        return subprocess.Popen(argv, cwd=root, stdin=pipe, stdout=pipe, stderr=errors, env=added)  # noqa: S603
    except OSError as error:
        msg = f"cannot run git in {root}: {error.strerror}"
        raise HistoryError(msg) from error
