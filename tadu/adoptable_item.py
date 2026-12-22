"""The source, as its provider has it, when it can be adopted."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem


def adoptable_item(provider: Provider, source_id: str) -> ProviderItem:
    """The item with its details; ProviderError unless it is open."""
    item = provider_items(provider, (source_id,), details=True)[source_id]
    if item.state != "open":
        msg = f"the source is {item.state}: only an open one can be adopted"
        raise ProviderError(msg)
    return item
