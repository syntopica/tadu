"""Validate where a moved task went."""

from __future__ import annotations

from tadu.check_task_id import check_task_id
from tadu.check_task_text import check_task_text

MESSAGE = "must hold task, a task id, and may hold repository, a name on one line"


def check_moved_to(value: object) -> str | None:
    """A message unless the value names the new task, and at most a repository beside it."""
    if (
        not isinstance(value, dict)
        or value.keys() - {"task", "repository"}
        or check_task_id(value.get("task"))
        or ("repository" in value and check_task_text(value["repository"]))
    ):
        return MESSAGE
    return None
