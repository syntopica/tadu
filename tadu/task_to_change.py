"""Pick the task a change or a close names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.load_task_files import load_task_files
from tadu.locate_task import locate_task
from tadu.read_named_task import read_named_task
from tadu.short_task_ids import short_task_ids
from tadu.task_command_error import TaskCommandError
from tadu.task_str import task_str
from tadu.todo_layout import OPEN_DIR

if TYPE_CHECKING:
    import argparse
    from pathlib import Path

    from tadu.task_file import TaskFile


def task_to_change(
    todo: Path, args: argparse.Namespace, *, open_only: bool, finishing: bool = False
) -> TaskFile:
    """The task named by --id, else the one open task whose title contains --match.

    With `open_only`, a closed task named by its id is refused. With `finishing` (a close), a
    task in both open/ and closed/, as a close that stopped halfway leaves it, gives its open
    file, to finish that close; any other command is told how to finish it. TaskCommandError
    when no task, or more than one, is named.
    """
    match = getattr(args, "match", None)
    if args.id:
        found = locate_task(todo, args.id, open_when_split=finishing)
        # path-name: open/ is the directory of a backlog's open tasks; the backlog found it there.
        if open_only and found.path.parent.name != OPEN_DIR:
            raise TaskCommandError(closed_task_refusal(todo, found.task))
        return found
    if not match:
        msg = "give --id, or --match with text from the task's title"
        raise TaskCommandError(msg)
    files, _ = load_task_files(todo, (OPEN_DIR,))
    candidates = [file for file in files if match in (task_str(file.task, "title") or "")]
    if len(candidates) == 1:
        return read_named_task(candidates[0].path)
    short = short_task_ids(todo) if candidates else {}
    names = ", ".join(
        # path-name: the file stem is the task id
        f"{short[file.path.stem]} {task_str(file.task, 'title')!r}"
        for file in candidates
    )
    msg = f"{len(candidates)} open tasks match {match!r}" + (f": {names}" if names else "")
    raise TaskCommandError(msg)
