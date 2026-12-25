"""Tell a task backlog (format v2) from a Markdown one."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.refuse_newer_format import refuse_newer_format
from tadu.refuse_two_backlogs import refuse_two_backlogs
from tadu.todo_folder import todo_folder
from tadu.todo_layout import TODO_CONFIG

if TYPE_CHECKING:
    from pathlib import Path


def is_task_backlog(directory: Path) -> bool:
    """True when the directory holds .tadu/tadu.json, or todo/tadu.json as tadu 0.2 wrote it.

    NewerFormatError if a newer tadu wrote it, TwoBacklogsError when both folders hold tasks.
    """
    config = todo_folder(directory) / TODO_CONFIG
    if not config.is_file():
        return False
    refuse_newer_format(config)
    refuse_two_backlogs(directory)
    return True
