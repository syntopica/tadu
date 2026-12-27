"""Rewrite the task files of a backlog that are not in canonical form."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.canonical_task_text import canonical_task_text
from tadu.load_task_files import load_task_files
from tadu.task_command_error import TaskCommandError
from tadu.write_file_atomically import write_file_atomically

if TYPE_CHECKING:
    from pathlib import Path


def fmt_task_files(todo: Path, *, write: bool) -> tuple[Path, ...]:
    """The task files rewritten (or, without `write`, that would be).

    TaskCommandError when a file changed while tadu worked.
    """
    changed = [
        file
        for file in load_task_files(todo)[0]
        if file.writable and file.text.replace("\r\n", "\n") != canonical_task_text(file.task)
    ]
    for file in changed if write else ():
        if not backlog_unchanged((file.path, file.text)):
            # path-name: the message names the file
            msg = f"stopped at {file.path.name}"
            raise TaskCommandError(msg)
        write_file_atomically(file.path, canonical_task_text(file.task))
    return tuple(file.path for file in changed)
