"""Ask about sources so that one bad item fails alone."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem


def provider_items_each(provider: Provider, ids: tuple[str, ...]) -> dict[str, ProviderItem | str]:
    """The item, or the text of the failure, for every ID.

    One request for all. After an answer that cannot be used, one per ID; after a program
    that cannot start or runs out of time, nothing more is asked.
    """
    # keys: a repeated ID is one question
    wanted = tuple(dict.fromkeys(ids))
    found: dict[str, ProviderItem | str] = {}
    try:
        found.update(provider_items(provider, wanted))
    except ProviderError as error:
        if error.silent or len(wanted) == 1:
            # keys: `wanted` holds each ID once
            return dict.fromkeys(wanted, str(error))
    else:
        return found
    for position, source_id in enumerate(wanted):
        try:
            found.update(provider_items(provider, (source_id,)))
        except ProviderError as failure:
            if failure.silent:
                # keys: `wanted` holds each ID once; none of these is answered yet
                found.update(dict.fromkeys(wanted[position:], str(failure)))
                break
            # keys: `wanted` holds each ID once
            found[source_id] = str(failure)
    return found
