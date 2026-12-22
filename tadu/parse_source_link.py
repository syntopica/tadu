"""Read the text of one link file."""

from __future__ import annotations

from tadu.is_real_date import is_real_date
from tadu.parse_linked_tasks import parse_linked_tasks
from tadu.provider_error import ProviderError
from tadu.source_link import SourceLink
from tadu.source_link_data import source_link_data
from tadu.source_link_error import SourceLinkError
from tadu.split_source import split_source


def parse_source_link(name: str, text: str) -> SourceLink:
    """The link; SourceLinkError for anything not exactly version 1, so nothing is half read."""
    data = source_link_data(text)
    source, revision = data["source"], data["revision"]
    if not isinstance(source, str) or not isinstance(revision, str):
        msg = "source and revision must be texts"
        raise SourceLinkError(msg)
    if len(revision) not in range(1, 201):
        msg = "revision is not 1 to 200 characters"
        raise SourceLinkError(msg)
    try:
        split_source(source)
    except ProviderError as error:
        raise SourceLinkError(str(error)) from error
    released = data.get("released")
    if "released" in data and not is_real_date(released):
        msg = "released is not a date"
        raise SourceLinkError(msg)
    return SourceLink(
        name,
        source,
        revision,
        parse_linked_tasks(data["tasks"]),
        None if released is None else str(released),
    )
