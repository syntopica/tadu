"""The init command."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.create_missing_file import create_missing_file
from tadu.fresh_log_text import fresh_log_text
from tadu.fresh_todo_text import fresh_todo_text
from tadu.init_end_line import init_end_line
from tadu.is_blocked_target import is_blocked_target
from tadu.is_task_backlog import is_task_backlog
from tadu.leftover_patterns import REPOSITORY_TEMPORARY
from tadu.remove_stale_temporaries import remove_stale_temporaries
from tadu.run_sync import run_sync

if TYPE_CHECKING:
    from datetime import date


def run_init(path: str, file: str | None, *, write: bool, today: date) -> int:
    """Add the rule block, then create the backlog files that are missing."""
    root = Path(path)
    targets = ((root / "TODO.md", fresh_todo_text()), (root / "TODO_LOG.md", fresh_log_text(today)))
    blocked = [target for target, _ in targets if is_blocked_target(target)]
    if blocked:
        print(f"{blocked[0]}: not a regular file; fix by hand", file=sys.stderr)
        return 2
    if is_task_backlog(root):
        print(f"{root}: has a task backlog (format 2), so it gets no TODO.md", file=sys.stderr)
        return 2
    status = run_sync(path, file, write=write, adopt_legacy=False, brief=write)
    if status != 0:
        return status
    for target, text in targets:
        create_missing_file(target, text, write=write)
    if write:  # a write killed late leaves nothing to write here, only its temporary file
        remove_stale_temporaries(root, REPOSITORY_TEMPORARY)
    print(init_end_line(path, write=write))
    return 0
