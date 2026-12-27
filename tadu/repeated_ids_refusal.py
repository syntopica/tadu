"""Decide whether a migration can tell a backlog's task files apart."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_str import task_str

if TYPE_CHECKING:
    from tadu.task_file import TaskFile


def repeated_ids_refusal(files: tuple[TaskFile, ...]) -> str | None:
    """Why not, when two files hold one id: completing would keep one and lose the other's text."""
    seen: dict[str, TaskFile] = {}
    for file in files:
        task_id = task_str(file.task, "id") or ""
        first = seen.setdefault(task_id, file)
        if first is not file:
            return (
                f"{first.path} and {file.path} are both {task_id}; keep one of them first "
                "(tadu doctor says which one a stopped close left)"
            )
    return None
