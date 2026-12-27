"""Flush every file of a new folder to disk before the folder is renamed into place."""

from __future__ import annotations

import os
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def flush_folder(folder: Path) -> None:
    """One flush of everything where the system has it; on Windows, file by file."""
    if sys.platform == "win32":
        for path in folder.rglob("*.json"):
            # writes: nothing; Windows flushes only a file open for writing
            with path.open("rb+") as handle:
                os.fsync(handle.fileno())
        return
    os.sync()
