"""Read a link's `tasks`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.parse_linked_task import parse_linked_task
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask


def parse_linked_tasks(entries: object) -> tuple[LinkedTask, ...]:
    """At least one task, none twice, each with its own mark; SourceLinkError otherwise."""
    if not isinstance(entries, list) or not entries:
        msg = "it has no tasks"
        raise SourceLinkError(msg)
    tasks = tuple(parse_linked_task(entry) for entry in entries)
    if len({(task.repository, task.task) for task in tasks}) != len(tasks):
        msg = "a task is listed twice"
        raise SourceLinkError(msg)
    if len({task.mark for task in tasks}) != len(tasks):
        msg = "two tasks carry the same mark"
        raise SourceLinkError(msg)
    return tasks
