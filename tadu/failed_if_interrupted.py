"""Do not let an unfinished settle leave the last good result in place."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.save_settle_status import save_settle_status
from tadu.settle_status import SettleStatus

if TYPE_CHECKING:
    import argparse
    from collections.abc import Iterator


@contextmanager
def failed_if_interrupted(args: argparse.Namespace) -> Iterator[None]:
    """With `--write`, save `failed` for any exception that leaves the block, then raise it."""
    try:
        yield
    except BaseException:
        if args.write:
            last = SettleStatus(datetime.now(UTC), "failed", 0, 0)
            save_settle_status(Path(args.workspace), last)
        raise
