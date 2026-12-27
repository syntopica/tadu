"""Read the output of `git log -z --raw` in tadu's format."""

from __future__ import annotations

from itertools import islice
from typing import TYPE_CHECKING

from tadu.git_commit import GitCommit
from tadu.raw_file_change import raw_file_change

if TYPE_CHECKING:
    from tadu.git_file_change import GitFileChange

SHORT = 10  # hex digits shown for a commit, as for a task id


def parse_git_log(output: str) -> tuple[GitCommit, ...]:
    """The commits, newest first as git printed them.

    A NUL ends every value: the five of the header, then for each file a raw line, which starts
    with a colon, and its path. The short form of a commit is its first SHORT hex digits:
    `-z --no-abbrev` gives full ids only.
    """
    values = iter(output.split("\0"))
    found: list[tuple[list[str], list[GitFileChange]]] = []
    for value in values:
        token = value.strip("\n")
        if token.startswith(":"):
            found[-1][1].append(raw_file_change(token, next(values)))
        elif token:
            found.append(([token, *islice(values, 4)], []))
    return tuple(
        GitCommit(sha, sha[:SHORT], tuple(parents.split()), date, author, subject, tuple(files))
        for (sha, parents, date, author, subject), files in found
    )
