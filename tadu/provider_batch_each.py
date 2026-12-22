"""Ask about one batch of sources so that one bad item fails alone."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem


def provider_batch_each(
    provider: Provider, wanted: tuple[str, ...]
) -> tuple[dict[str, ProviderItem | str], str | None]:
    """The item or the failure for every ID of `wanted`, which holds each once.

    One request for all. After an answer that cannot be used, one per ID; after a program
    that cannot start or runs out of time, nothing more is asked, and its failure is the
    second value.
    """
    found: dict[str, ProviderItem | str] = {}
    try:
        found.update(provider_items(provider, wanted))
    except ProviderError as error:
        if error.silent or len(wanted) == 1:
            # keys: `wanted` holds each ID once
            return dict.fromkeys(wanted, str(error)), str(error) if error.silent else None
    else:
        return found, None
    for position, source_id in enumerate(wanted):
        try:
            found.update(provider_items(provider, (source_id,)))
        except ProviderError as failure:
            if failure.silent:
                # keys: `wanted` holds each ID once; none of these is answered yet
                found.update(dict.fromkeys(wanted[position:], str(failure)))
                return found, str(failure)
            # keys: `wanted` holds each ID once
            found[source_id] = str(failure)
    return found, None
