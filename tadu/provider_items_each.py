"""Ask about any number of sources, a batch at a time."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_batch_each import provider_batch_each

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem

# what the protocol allows in one `get`
_BATCH = 100


def provider_items_each(provider: Provider, ids: tuple[str, ...]) -> dict[str, ProviderItem | str]:
    """The item, or the text of the failure, for every ID.

    A provider that gives no answer is not asked the batches that remain: their IDs get
    the same failure.
    """
    # keys: a repeated ID is one question
    wanted = tuple(dict.fromkeys(ids))
    found: dict[str, ProviderItem | str] = {}
    for start in range(0, len(wanted), _BATCH):
        answers, silent = provider_batch_each(provider, wanted[start : start + _BATCH])
        found |= answers
        if silent is not None:
            # keys: `wanted` holds each ID once; none of these is answered yet
            found |= dict.fromkeys(wanted[start + _BATCH :], silent)
            break
    return found
