"""Replace a fact file's content in place."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.fact_write_error import FactWriteError
from tadu.read_text_exact import read_text_exact
from tadu.write_file_atomically import write_file_atomically

if TYPE_CHECKING:
    from pathlib import Path


def rewrite_fact_file(target: Path, text: str) -> None:
    """Write `text` over `target` unless the file changed while this command ran.

    The collection's lock keeps tadu writers apart; this check only guards the last moment.
    """
    if not backlog_unchanged((target, read_text_exact(target))):
        msg = f"{target}: changed while tadu worked; nothing written, run again"
        raise FactWriteError((msg,))
    write_file_atomically(target, text)
