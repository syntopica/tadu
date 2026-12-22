"""Find the one link that counts for a source."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.shown_text import shown_text
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.source_link import SourceLink


def active_link(links: tuple[SourceLink, ...], source: str) -> SourceLink | None:
    """The unreleased link of `source`, None without one; SourceLinkError for two or more."""
    found = [link for link in links if link.source == source and link.released is None]
    if len(found) > 1:
        named = ", ".join(link.name for link in found)
        # each part is bounded on its own: a long ID must not cut the names or the repair
        msg = (
            f"{len(found)} active links ({shown_text(named, 600)}): merge their `tasks` into one "
            f"file, delete the others from source-links/, push; source {shown_text(source, 200)}"
        )
        raise SourceLinkError(msg)
    return found[0] if found else None
