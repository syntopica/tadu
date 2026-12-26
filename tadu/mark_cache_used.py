"""Record that an item cache file is still in use."""

from __future__ import annotations

import contextlib
import os
import time
from typing import TYPE_CHECKING

from tadu.item_cache_settings import CACHE_MARK_SECONDS

if TYPE_CHECKING:
    from pathlib import Path


def mark_cache_used(path: Path) -> None:
    """Give the cache file the present time, at most once per CACHE_MARK_SECONDS.

    A backlog nobody changes is read from a file nobody writes, and remove_unused_caches goes by
    this time.
    """
    with contextlib.suppress(OSError):
        if path.stat().st_mtime < time.time() - CACHE_MARK_SECONDS:
            # writes: only the times of a derived cache file
            os.utime(path)
