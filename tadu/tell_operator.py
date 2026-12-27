"""Write a line for the person running the board."""

from __future__ import annotations

import sys


def tell_operator(line: str) -> None:
    """Write `line` to the standard error the process started with.

    Not `sys.stderr`: while a tool call runs, that is the call's errors, which its caller reads.
    """
    (sys.__stderr__ or sys.stderr).write(f"{line}\n")
