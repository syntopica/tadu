"""Put a migrated backlog in place and remove the files it was made from."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from tadu.apply_backlog_move import apply_backlog_move
from tadu.backlog_unchanged import backlog_unchanged
from tadu.format_1_header import format_1_header
from tadu.fresh_todo_config_text import fresh_todo_config_text
from tadu.plan_index_move import plan_index_move
from tadu.remove_unchanged import remove_unchanged
from tadu.stage_task_backlog import stage_task_backlog
from tadu.todo_layout import TODO_DIR

if TYPE_CHECKING:
    from pathlib import Path


def write_migration(
    root: Path,
    texts: dict[str, str],
    tasks: tuple[dict[str, object], ...],
    categories: dict[str, str],
) -> bool:
    """Write .tadu/ whole, then remove the files of `texts`; False after reporting an edited one.

    Writing thousands of tasks takes seconds, and an editor does not take tadu's lock: a file
    that no longer holds the text the tasks were made from is kept. The conversation index goes
    into .tadu/ too.
    """
    config = fresh_todo_config_text(categories, format_1_header(texts))
    staging = stage_task_backlog(root, tasks, config)
    read = [(root / name, text) for name, text in texts.items()]
    if not backlog_unchanged(*read):
        # writes: the staging folder this run made, of a text that is no longer the backlog's
        shutil.rmtree(staging, ignore_errors=True)
        return False
    if (root / TODO_DIR).is_dir():
        # writes: the empty .tadu/ migration_refusal lets pass, which Windows renames nothing onto
        (root / TODO_DIR).rmdir()
    # writes: the staged .tadu/ into place, whole; migration_refusal found none there
    staging.replace(root / TODO_DIR)
    apply_backlog_move(root, plan_index_move(root, root / TODO_DIR))
    return remove_unchanged(read)
