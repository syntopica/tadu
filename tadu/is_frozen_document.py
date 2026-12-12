"""Whether a document is a frozen snapshot."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

_MARKER = "<!-- tadu:frozen -->"


def is_frozen_document(path: Path) -> bool:
    """Whether the file's first line is `<!-- tadu:frozen -->`; unreadable counts as not frozen."""
    try:
        with path.open(encoding="utf-8") as handle:
            return handle.readline().strip() == _MARKER
    except (OSError, UnicodeDecodeError):
        return False
