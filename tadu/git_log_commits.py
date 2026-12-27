"""The commits that changed some files."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_log_format import GIT_LOG_FORMAT, LOG_ENCODING
from tadu.parse_git_log import parse_git_log
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.git_commit import GitCommit

LOG_ARGS = (
    "-c",
    "diff.relative=false",  # --no-relative needs git 2.28
    "log",
    "--ignore-missing",
    "--stdin",
    "--date-order",
    "-c",
    "--raw",
    "-z",
    "--root",
    "--no-abbrev",
    "--no-renames",
    "--no-color",
    "--no-show-signature",
    LOG_ENCODING,
    GIT_LOG_FORMAT,
)


def git_log_commits(
    root: Path,
    pathspecs: tuple[str, ...],
    revs: tuple[str, ...] = ("HEAD",),
) -> tuple[GitCommit, ...]:
    """Commits the revisions select that changed a file the pathspecs (relative to root) match.

    Newest first, never a parent before its children; none in a repository without commits.
    Merges appear when they left a file different from every parent.
    """
    data = "\n".join((*revs, "--", *pathspecs, ""))
    return parse_git_log(run_git(root, LOG_ARGS, data))
