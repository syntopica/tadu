"""Every link of a workspace commit, when all of them can be read."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.invalid_link_advice import INVALID_LINK_ADVICE
from tadu.read_source_links import read_source_links
from tadu.shown_text import shown_text
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip
    from tadu.source_link import SourceLink


def readable_source_links(tip: RemoteTip) -> tuple[SourceLink, ...]:
    """SourceLinkError naming the invalid files: any of them may be the link of a source."""
    valid, invalid = read_source_links(tip)
    if invalid:
        named = "; ".join(f"{name}: {reason}" for name, reason in invalid)
        # the advice comes first, so no number of names can cut it
        msg = f"an invalid file in source-links/: {INVALID_LINK_ADVICE}: {shown_text(named, 1000)}"
        raise SourceLinkError(msg)
    return valid
