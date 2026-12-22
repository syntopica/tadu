"""The link a source has once it is released."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.active_link import active_link
from tadu.shown_text import shown_text
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from datetime import date

    from tadu.source_link import SourceLink


def released_link(links: tuple[SourceLink, ...], source: str, today: date) -> SourceLink:
    """The source's active link, released `today`; SourceLinkError unless there is one.

    The error names the day of an earlier release, so a second run can tell the first one landed.
    """
    link = active_link(links, source)
    if link is None:
        days = [x.released for x in links if x.source == source and x.released is not None]
        earlier = f": it was released on {max(days)}" if days else ""
        msg = shown_text(f"no active link for {source}{earlier}", 1100)
        raise SourceLinkError(msg)
    return replace(link, released=today.isoformat())
