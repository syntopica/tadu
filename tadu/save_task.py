"""Validate a task, then write it where its state says, or only say what would change."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.agent_direction_problem import agent_direction_problem
from tadu.canonical_task_text import canonical_task_text
from tadu.new_relation_problems import new_relation_problems
from tadu.task_command_error import TaskCommandError
from tadu.task_location import task_location
from tadu.task_problems import task_problems
from tadu.todo_layout import ARCHIVE_DIR
from tadu.without_empty_values import without_empty_values
from tadu.write_task_file import write_task_file

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def save_task(  # noqa: PLR0913 - `copy` names the one other file a rerun may replace
    todo: Path,
    task: dict[str, object],
    old: TaskFile | None,
    *,
    write: bool,
    copy: TaskFile | None = None,
) -> str:
    """The relative path written (or to be written); TaskCommandError when the task is invalid.

    Empty values count as absent, as the writer leaves them out. Every command writes through
    here, so none can produce a file doctor would reject. A file from a newer format version is
    never rewritten. `copy` is the file a stopped command already wrote where the task goes; any
    other file there is another task's, and is refused.
    """
    if old is not None and not old.writable:
        msg = f"{old.path.name}: written by a newer tadu format; this tool will not rewrite it"
        raise TaskCommandError(msg)
    cleaned = without_empty_values(task)
    problems = task_problems(cleaned)
    if old is not None and not problems:
        problems = new_relation_problems(todo, cleaned, old)
    direction = agent_direction_problem(cleaned)
    if direction is not None and (old is None or agent_direction_problem(old.task) is None):
        problems = (*problems, direction)
    if problems:
        msg = "refused, the task would be invalid: " + "; ".join(problems)
        raise TaskCommandError(msg)
    target = task_location(todo, cleaned)
    if old and old.path.is_relative_to(todo / ARCHIVE_DIR) and cleaned.get("closed"):
        target = old.path
    if target.exists() and target not in {file.path for file in (old, copy) if file is not None}:
        msg = f"{target.relative_to(todo.parent).as_posix()}: already exists; nothing written"
        raise TaskCommandError(msg)
    if write:
        write_task_file(target, canonical_task_text(cleaned), old, copy)
    return target.relative_to(todo.parent).as_posix()
