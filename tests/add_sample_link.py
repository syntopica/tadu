from sample_link import LINK

from tadu.source_link import SourceLink


def add_sample_link(_links: tuple[SourceLink, ...]) -> SourceLink:
    """An `edit` for publish_link that always makes the sample link."""
    return LINK
