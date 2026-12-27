"""The init command for a task backlog (format 2)."""

from __future__ import annotations

import sys
from pathlib import Path

from tadu.create_missing_file import create_missing_file
from tadu.fresh_todo_config_text import fresh_todo_config_text
from tadu.init_end_line import init_end_line
from tadu.leftover_patterns import REPOSITORY_TEMPORARY
from tadu.remove_stale_temporaries import remove_stale_temporaries
from tadu.run_sync import run_sync
from tadu.task_init_refusal import task_init_refusal
from tadu.todo_folder import todo_folder
from tadu.todo_layout import TODO_CONFIG


def run_task_init(path: str, file: str | None, *, write: bool) -> int:
    """Add the rule block, then create .tadu/tadu.json when it is missing.

    A repository that already has a TODO.md is pointed to tadu migrate instead.
    """
    root = Path(path)
    if refusal := task_init_refusal(root):
        print(refusal, file=sys.stderr)
        return 2
    target = todo_folder(root) / TODO_CONFIG
    status = run_sync(path, file, write=write, adopt_legacy=False, brief=write, task_backlog=True)
    if status != 0:
        return status
    if write:
        # writes: creates the first files of a new task backlog, refusing an existing one
        target.parent.mkdir(exist_ok=True)
    create_missing_file(target, fresh_todo_config_text(), write=write)
    if write:  # a write killed late leaves nothing to write here, only its temporary file
        for folder in (root, target.parent):
            remove_stale_temporaries(folder, REPOSITORY_TEMPORARY)
    print(init_end_line(path, write=write))
    return 0
