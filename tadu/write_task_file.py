"""Write the file of a task, and remove the one it was in, without replacing another."""

from __future__ import annotations

import stat
from typing import TYPE_CHECKING

from tadu.backlog_unchanged import backlog_unchanged
from tadu.create_file_exclusively import create_file_exclusively
from tadu.holds_text import holds_text
from tadu.task_command_error import TaskCommandError
from tadu.write_file_atomically import write_file_atomically

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def write_task_file(target: Path, text: str, old: TaskFile | None, copy: TaskFile | None) -> None:
    """Replace the file read as `old` or `copy` when it is `target`, else create `target`.

    Each file is checked against the text read just before it is replaced or removed, so an edit
    made meanwhile is kept and reported. A task that changes file keeps the file's mode.
    """
    read = [file for file in (old, copy) if file is not None]
    for file in read:
        if not backlog_unchanged((file.path, file.text)):
            msg = f"{file.path.name}: changed since tadu read it; nothing written, run again"
            raise TaskCommandError(msg)
    # writes: one file per task, written atomically
    target.parent.mkdir(parents=True, exist_ok=True)
    if any(file.path == target for file in read):
        write_file_atomically(target, text)
    else:
        try:
            mode = stat.S_IMODE(read[0].path.stat().st_mode) if read else None
            create_file_exclusively(target, text, mode=mode)
        except FileExistsError as error:
            msg = f"{target}: another file appeared there; nothing written, run again"
            raise TaskCommandError(msg) from error
    if old is None or old.path == target:
        return
    if not holds_text(old.path, old.text):
        msg = f"{old.path}: changed while {target} was written; both are kept, merge them by hand"
        raise TaskCommandError(msg)
    # writes: the file a task was in goes once the one it is in now exists
    old.path.unlink()
