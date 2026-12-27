"""Write one item cache file."""

from __future__ import annotations

import contextlib
import json
import os
import secrets
from typing import TYPE_CHECKING

from tadu.item_cache_settings import ITEM_CACHE_VERSION
from tadu.leftover_patterns import CACHE_TEMPORARY
from tadu.remove_stale_temporaries import remove_stale_temporaries
from tadu.remove_unused_caches import remove_unused_caches

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path


def write_item_cache(path: Path, entries: Mapping[str, Sequence[object]]) -> None:
    """Replace the cache file in one step; a cache that cannot be written is simply skipped.

    It holds task text, so only this user can read it, whatever the repository's own modes.
    """
    # path-name: a temporary name next to the one cache file
    temporary = path.with_name(f"{path.name}.{secrets.token_hex(4)}.tmp")
    try:
        # writes: a derived, git-ignored cache; it is replaced in one step and a failed write is skipped
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # writes: a derived, git-ignored cache; it is replaced in one step and a failed write is skipped
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        # writes: the descriptor just created
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps({"version": ITEM_CACHE_VERSION, "entries": entries}))
        # writes: a derived, git-ignored cache; it is replaced in one step and a failed write is skipped
        temporary.replace(path)
        remove_stale_temporaries(path.parent, CACHE_TEMPORARY)
        remove_unused_caches(path.parent)
    except OSError:
        with contextlib.suppress(OSError):
            # writes: a derived, git-ignored cache; it is replaced in one step and a failed write is skipped
            temporary.unlink(missing_ok=True)
