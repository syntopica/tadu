"""Whether a file still holds the text a command read."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_text_exact import read_text_exact
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path


def holds_text(path: Path, text: str) -> bool:
    """True when the file has exactly the text; one that cannot be read does not."""
    try:
        return read_text_exact(path) == text
    except UnreadableFileError:
        return False
