"""Find the files of a task by its id or a unique prefix of it."""

from __future__ import annotations

from glob import escape
from typing import TYPE_CHECKING

from tadu.several_match import several_match
from tadu.task_command_error import TaskCommandError
from tadu.task_key_problem import task_key_problem
from tadu.todo_layout import ARCHIVE_DIR, CLOSED_DIR, OPEN_DIR, TASK_SUFFIX

if TYPE_CHECKING:
    from pathlib import Path


def task_paths(todo: Path, key: str) -> list[Path]:
    """The files of the one task whose id is `key`, or starts with it (10 characters or more).

    One file, or more when a stopped command or a merge left copies, the one in open/ first.
    Files are found by name, so the archive is not parsed. TaskCommandError when no task or
    more than one matches.
    """
    problem = task_key_problem(key)
    if problem:
        msg = f"{key}: {problem}"
        raise TaskCommandError(msg)
    found = [
        path
        for folder in (OPEN_DIR, CLOSED_DIR, ARCHIVE_DIR)
        for path in sorted((todo / folder).rglob(f"{escape(key)}*{TASK_SUFFIX}"))
    ]
    # path-name: the file stem is the task id, unique within one backlog
    found = [path for path in found if path.stem == key] or found
    if not found:
        msg = f"{key}: no such task"
        raise TaskCommandError(msg)
    # path-name: the file stem is the task id, unique within one backlog
    ids = sorted({path.stem for path in found})
    if len(ids) > 1:
        msg = f"{key}: {several_match(ids, 'tasks')}"
        raise TaskCommandError(msg)
    return found
