"""Start a backlog in the format asked for."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.init_format import init_format
from tadu.run_init import run_init
from tadu.run_task_init import run_task_init

if TYPE_CHECKING:
    from datetime import date


def start_backlog(  # noqa: PLR0913 - what the command line gives
    path: str, file: str | None, *, given: str | None, write: bool, today: date
) -> int:
    """`tadu init`: choose the format, then start it; run under the lock of the repository.

    Choosing under the lock keeps two of them from starting one format each.
    """
    if init_format(given, path) == "2":
        return run_task_init(path, file, write=write)
    return run_init(path, file, write=write, today=today)
