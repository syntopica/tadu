"""Write a fact to the folder of its new state and remove the file it was in."""

from __future__ import annotations

import stat
from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.create_file_exclusively import create_file_exclusively
from tadu.fact_write_error import FactWriteError
from tadu.holds_text import holds_text

if TYPE_CHECKING:
    from pathlib import Path


def move_fact_file(previous: Path, before: str, target: Path, text: str) -> None:
    """Create `target`, unless a stopped move did, then delete `previous`.

    The old file goes last, so a crash keeps the fact, and only while it still holds `before`,
    the text the command read. The new file keeps its mode. FactWriteError when it changed.
    """
    if not backlog_unchanged((previous, before)):
        msg = f"{previous}: changed while tadu worked; nothing written, run again"
        raise FactWriteError((msg,))
    if not target.exists():
        create_file_exclusively(target, text, mode=stat.S_IMODE(previous.stat().st_mode))
    if not holds_text(previous, before):
        msg = f"{previous}: changed while {target} was written; both are kept, merge them by hand"
        raise FactWriteError((msg,))
    # writes: the old file goes only after the destination exists, so a crash keeps the fact
    previous.unlink()
