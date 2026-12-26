"""Hold the locks of two backlogs at once."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING

from tadu.backlog_lock import backlog_lock

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@contextlib.contextmanager
def backlog_locks(one: Path, other: Path) -> Iterator[None]:
    """Lock both roots, which must be two directories, until the block ends.

    Always in the same order, whichever is given first: two moves in opposite directions
    would otherwise each hold one lock and wait for the other.
    """
    first, second = sorted((one, other), key=lambda root: (root.stat().st_dev, root.stat().st_ino))
    with backlog_lock(first), backlog_lock(second):
        yield
