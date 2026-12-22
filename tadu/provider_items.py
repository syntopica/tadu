"""Ask a provider about sources."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.parse_provider_item import parse_provider_item
from tadu.provider_answer import provider_answer
from tadu.provider_error import ProviderError

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem


def provider_items(
    provider: Provider, ids: tuple[str, ...], *, details: bool = False
) -> dict[str, ProviderItem]:
    """One `get` for all `ids`; the answer must hold exactly them, once each."""
    # keys: a repeated ID is one question
    wanted = list(dict.fromkeys(ids))
    if not wanted:
        return {}
    request: dict[str, object] = {
        "protocol": 1,
        "operation": "get",
        "ids": wanted,
        "details": details,
    }
    values = provider_answer(provider, request).get("items")
    items = [
        parse_provider_item(provider.name, value)
        for value in (values if isinstance(values, list) else [])
    ]
    if sorted(item.id for item in items) != sorted(wanted):
        msg = f"provider {provider.name}: the answer does not hold the items asked for, once each"
        raise ProviderError(msg)
    # keys: each asked ID once, checked above
    return {item.id: item for item in items}
