"""Replace a fact file's content in place."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.fact_write_error import FactWriteError
from tadu.write_file_atomically import write_file_atomically

if TYPE_CHECKING:
    from pathlib import Path


def rewrite_fact_file(target: Path, text: str, before: str) -> None:
    """Write `text` over `target` unless it no longer holds `before`, the text the command read.

    FactWriteError when it changed; UnreadableFileError when it cannot be read.
    """
    if not backlog_unchanged((target, before)):
        msg = f"{target}: changed while tadu worked; nothing written, run again"
        raise FactWriteError((msg,))
    write_file_atomically(target, text)
