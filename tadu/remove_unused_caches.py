"""Remove the item cache files no command has used for weeks."""

from __future__ import annotations

import contextlib
import os
import time
from pathlib import Path

from tadu.item_cache_settings import CACHE_FILE, CACHE_UNUSED_SECONDS


def remove_unused_caches(directory: Path) -> None:
    """Delete the cache files of `directory` last used over CACHE_UNUSED_SECONDS ago.

    Each folder of each checkout has its own file, so removed worktrees and temporary clones
    would leave theirs forever. A file that cannot be checked or removed is left alone.
    """
    cutoff = time.time() - CACHE_UNUSED_SECONDS
    try:
        entries = list(os.scandir(directory))
    except OSError:
        return
    for entry in entries:
        # path-name: only tadu's own cache file names, in its cache directory
        if not CACHE_FILE.fullmatch(entry.name):
            continue
        with contextlib.suppress(OSError):
            if entry.is_file(follow_symlinks=False) and entry.stat().st_mtime < cutoff:
                # writes: a derived cache, rebuilt from the task files when it is needed again
                Path(entry.path).unlink()
