"""Report a failed fact command and give its exit status."""

from __future__ import annotations

import sys

from tadu.fact_write_error import FactWriteError
from tadu.unreadable_file_error import UnreadableFileError


def fact_error_status(name: str, error: Exception, *, group: str = "fact") -> int:
    """Print the error on stderr, one line per problem; 1 when the file or format refuses, else 2.

    A fact file that cannot be read or the format refuses is 1; usage, scope, a damaged
    manifest and an `init` that lost a race (FileExistsError) are 2.
    """
    if isinstance(error, FileExistsError):
        print(f"tadu {group} {name}: {error.filename} already exists", file=sys.stderr)
        return 2
    problems = error.problems if isinstance(error, FactWriteError) else (str(error),)
    for problem in problems:
        print(f"tadu {group} {name}: {problem}", file=sys.stderr)
    return 1 if isinstance(error, FactWriteError | UnreadableFileError) else 2
