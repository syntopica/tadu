"""Find the link a move planned to change, as the workspace's remote has it now."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.relinked_source import relinked_source
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.link_move import LinkMove
    from tadu.source_link import SourceLink


def current_source_link(
    links: tuple[SourceLink, ...], planned: SourceLink, move: LinkMove
) -> SourceLink:
    """The link of that name; SourceLinkError when it is gone or follows other tasks by now.

    Its revision may be newer, and its tasks may have moved already, in a run that stopped.
    """
    held = next((link for link in links if link.name == planned.name), None)
    if (
        held is None
        or held.released is not None
        or held.source != planned.source
        or held.tasks not in (planned.tasks, relinked_source(planned, move).tasks)
    ):
        msg = f"source-links/{planned.name} was changed or removed while the task moved"
        raise SourceLinkError(msg)
    return held
