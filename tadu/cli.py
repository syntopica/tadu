"""Command-line entry point: every tadu command, for both backlog formats, and the hook."""

from __future__ import annotations

import sys

from tadu.dispatch import dispatch
from tadu.escape_controls import escape_controls
from tadu.main_help import main_help
from tadu.newer_format_error import NewerFormatError
from tadu.read_arguments import read_arguments
from tadu.signed_in_login import SIGNED_IN_LOGIN
from tadu.two_backlogs_error import TwoBacklogsError
from tadu.unreadable_file_error import UnreadableFileError
from tadu.utf8_output import utf8_output


def main(argv: list[str] | None = None) -> int:
    """Parse the command line and dispatch to one command, importing only what it runs.

    Without a command it prints the help. Options the command line leaves out come from config files; one that cannot be used
    stops the command, exit 2, as does a backlog written in a newer format or one that cannot be read, and a file
    or folder the system refuses (the hook still exits 0, so it never blocks a tool call).
    """
    if argv is None:
        utf8_output()
    try:
        words = sys.argv[1:] if argv is None else argv
        args = read_arguments(words or ["--help"], main_help())
        return args if isinstance(args, int) else dispatch(args, main)
    except UnicodeEncodeError:
        message = (
            "tadu: a text is not valid Unicode (half a character, or a byte that is not UTF-8)"
        )
        print(message, file=sys.stderr)
        return 2
    except (NewerFormatError, TwoBacklogsError, UnreadableFileError, OSError) as error:
        if isinstance(error, OSError) and SIGNED_IN_LOGIN.get() is not None:
            raise  # a team board's own log gets the path, not the person who asked
        print(f"tadu: {escape_controls(str(error))}", file=sys.stderr)
        return 0 if (sys.argv[1:] if argv is None else argv)[:1] == ["hook"] else 2


if __name__ == "__main__":
    sys.exit(main())
