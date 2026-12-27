"""Pick the task a change or a close names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.locate_task import locate_task
from tadu.matched_open_task import matched_open_task
from tadu.task_command_error import TaskCommandError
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
    match = getattr(args, "match", None) or ""
    if not args.id and not match:
        msg = "give --id, or --match with text from the task's title"
        raise TaskCommandError(msg)
    found = locate_task(todo, args.id or matched_open_task(todo, match), open_when_split=finishing)
    # path-name: open/ is the directory of a backlog's open tasks; the backlog found it there.
    if open_only and found.path.parent.name != OPEN_DIR:
        raise TaskCommandError(closed_task_refusal(todo, found.task))
    return found
