"""The link a source has once a task is adopted for it."""

from __future__ import annotations

import uuid
from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.active_link import active_link
from tadu.source_link import SourceLink

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask


def adopted_link(
    links: tuple[SourceLink, ...], source: str, revision: str, task: LinkedTask
) -> SourceLink:
    """The source's active link with `revision` and `task`, or a new one.

    A task it already names keeps its place, so adopting the same thing twice changes nothing.
    SourceLinkError for two active links.
    """
    link = active_link(links, source)
    if link is None:
        return SourceLink(f"{uuid.uuid4()}.json", source, revision, (task,), None)
    named = (task.repository, task.task)
    tasks = tuple(task if (t.repository, t.task) == named else t for t in link.tasks)
    if task not in tasks:
        tasks = (*tasks, task)
    return replace(link, revision=revision, tasks=tasks)
