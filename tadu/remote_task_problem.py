"""Find why a fetched task cannot be believed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_place_problem import task_place_problem
from tadu.task_problems import task_problems

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.task_file import TaskFile


def remote_task_problem(file: TaskFile, linked: LinkedTask) -> str | None:
    """The first reason, None when there is none; the file's path is its place inside todo/."""
    task = file.task
    if not file.writable:
        return "written by a newer tadu"
    if problems := task_problems(task):
        return "; ".join(problems)
    if task["id"] != file.path.stem:
        return "the id does not match the file name"
    links = task.get("links")
    marked = linked.mark is None or (isinstance(links, list) and linked.mark in links)
    return task_place_problem(file) or (None if marked else "it does not carry the link's mark")
