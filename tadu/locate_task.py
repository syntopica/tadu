"""Find a task file by its id or a unique prefix of it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_named_task import read_named_task
from tadu.short_task_id import short_task_id
from tadu.task_command_error import TaskCommandError
from tadu.task_paths import task_paths
from tadu.todo_layout import CLOSED_DIR
from tadu.two_copies_advice import two_copies_advice

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def locate_task(todo: Path, key: str, *, open_when_split: bool = False) -> TaskFile:
    """The task whose id is `key`, or starts with it (10 characters or more); never a guess.

    TaskCommandError when no task or more than one matches, or the file cannot be read. A task in both open/ and closed/,
    as a close or a reopen that stopped halfway leaves it, gives its open file with
    `open_when_split` (to finish the close), else an error saying how to finish it.
    """
    first, *others = task_paths(todo, key)
    file = read_named_task(first)
    if not others:
        return file
    if open_when_split and [path.parent for path in others] == [todo / CLOSED_DIR]:
        return file
    advice = two_copies_advice(file, read_named_task(others[0]), todo)
    where = ", ".join(path.relative_to(todo).as_posix() for path in (first, *others))
    name = short_task_id(todo, first.stem)  # path-name: the file stem is the task id
    msg = f"{name}: {advice or f'in several files: {where}; keep one'}"
    raise TaskCommandError(msg)
