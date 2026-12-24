"""Read TODO_LOG.md for a change to the backlog."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.read_text_exact import read_text_exact
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path


def read_log_text(path: Path) -> str | None:
    """The exact text, "" for a log that does not exist; None after reporting an unreadable one."""
    try:
        return read_text_exact(path) if path.is_file() else ""
    except UnreadableFileError as error:
        print(f"{path}: {error.reason}; nothing written", file=sys.stderr)
        return None
