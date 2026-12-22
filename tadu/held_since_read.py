"""Say why what was pushed since the first read holds a link."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.active_link import active_link
from tadu.invalid_link_advice import INVALID_LINK_ADVICE
from tadu.invalid_link_sources import invalid_link_sources
from tadu.invalid_may_hold import invalid_may_hold
from tadu.read_source_links import read_source_links
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip
    from tadu.source_link import SourceLink


def held_since_read(
    tip: RemoteTip,
    link: SourceLink,
    invalid: set[tuple[str, str]],
    first: dict[str, str | None],
) -> str | None:
    """None when `link` still stands; new invalid files are added to `invalid`."""
    links, broken = read_source_links(tip)
    invalid.update(broken)
    if invalid_may_hold(link.source, invalid_link_sources(tip), first):
        return f"an invalid file in source-links/ may be about this source: {INVALID_LINK_ADVICE}"
    try:
        current = active_link(links, link.source)
    except SourceLinkError as error:
        return str(error)
    return None if current == link else "its link changed during this run: left for the next one"
