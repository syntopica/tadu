"""The slug of a category given to a command, by slug or by name."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.label_pattern import LABEL_PATTERN
from tadu.name_slug import name_slug
from tadu.read_todo_config import read_todo_config
from tadu.task_file_error import TaskFileError
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from pathlib import Path


def category_slug(todo: Path, given: str) -> str:
    """A declared slug; else the one category declared under that name; else the text's own slug.

    What no slug can be made of is returned as given, for the task's own check to refuse.
    """
    try:
        declared = read_todo_config(todo).get("categories")
    except (TaskFileError, UnreadableFileError):
        declared = None
    names = declared if isinstance(declared, dict) else {}
    wanted = given.strip().casefold()
    named = (slug for slug, name in names.items() if str(name).strip().casefold() == wanted)
    if given not in names and (slug := next(named, None)):
        return str(slug)
    return given if LABEL_PATTERN.match(given) else name_slug(given) or given
