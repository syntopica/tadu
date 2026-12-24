"""The file status of one folder entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os


def entry_status(entry: os.DirEntry[str]) -> os.stat_result | None:
    """Of the file, or of the link itself when it leads nowhere; None when the entry is gone."""
    for follow in (True, False):
        try:
            return entry.stat(follow_symlinks=follow)
        except OSError:
            continue
    return None
