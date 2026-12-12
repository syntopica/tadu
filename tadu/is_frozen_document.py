"""Whether a document is a frozen snapshot."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

_MARKER = b"<!-- tadu:frozen -->"
_HEAD_BYTES = 128


def is_frozen_document(path: Path) -> bool:
    """Whether the file's first line is `<!-- tadu:frozen -->`; unreadable counts as not frozen.

    Reads at most 128 bytes, so a file without line breaks costs no memory.
    """
    try:
        with path.open("rb") as handle:
            head = handle.read(_HEAD_BYTES)
    except OSError:
        return False
    return head.split(b"\n", 1)[0].strip() == _MARKER
