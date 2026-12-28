"""The file status of one folder entry."""

from __future__ import annotations

import os


def entry_status(entry: os.DirEntry[str]) -> os.stat_result | None:
    """Of the file, or of the link itself when it leads nowhere; None when the entry is gone.

    Asked of the system each time: on Windows `entry.stat()` answers from the folder listing, so a
    file moved since then would still seem to be there.
    """
    for follow in (True, False):
        try:
            return os.stat(entry, follow_symlinks=follow)  # noqa: PTH116 - runs once per task file
        except OSError:
            continue
    return None
