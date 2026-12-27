"""The last line of `tadu init`: what to run next."""

from __future__ import annotations

import shlex


def init_end_line(path: str, *, write: bool) -> str:
    """The first `tadu add`, or after a dry run how to write what it showed."""
    if not write:
        return "tadu init: dry run, nothing written; run again with --write"
    where = "" if path == "." else f" {shlex.quote(path)}"
    return f'next: tadu add{where} --title "What to do first" --write'
