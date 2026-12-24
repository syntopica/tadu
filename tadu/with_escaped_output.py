"""Run a command whose output may hold text someone else wrote."""

from __future__ import annotations

import sys
from contextlib import redirect_stderr, redirect_stdout
from typing import TYPE_CHECKING, TextIO, cast

from tadu.escaped_stream import EscapedStream

if TYPE_CHECKING:
    from collections.abc import Callable


def with_escaped_output(run: Callable[[], int]) -> int:
    """Run it with both streams escaped, so a stored title cannot send a terminal sequence."""
    out, err = (cast("TextIO", EscapedStream(stream)) for stream in (sys.stdout, sys.stderr))
    with redirect_stdout(out), redirect_stderr(err):
        return run()
