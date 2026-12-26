"""A source's link once its tasks moved."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.linked_task import LinkedTask

if TYPE_CHECKING:
    from tadu.link_move import LinkMove
    from tadu.source_link import SourceLink


def relinked_source(link: SourceLink, move: LinkMove) -> SourceLink:
    """The link with each moved task under its new repository and id, and the mark it had.

    A link that already says so stays equal, so relinking twice changes nothing.
    """
    return replace(
        link,
        tasks=tuple(
            LinkedTask(move.to, move.new_ids[task.task], task.mark)
            if task.repository == move.repository and task.task in move.new_ids
            else task
            for task in link.tasks
        ),
    )
