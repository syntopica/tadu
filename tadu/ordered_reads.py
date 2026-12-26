"""Read several checkouts at once."""

from __future__ import annotations

from contextvars import copy_context
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable


def ordered_reads[T, R](read: Callable[[T], R], roots: tuple[T, ...]) -> list[R]:
    """What `read` answers for each root, in their order; a few at a time, as each waits for git.

    One root is read in place, without importing the thread pool.
    """
    if len(roots) <= 1:
        return list(map(read, roots))
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(copy_context().run, read, root) for root in roots]
        return [job.result() for job in jobs]
