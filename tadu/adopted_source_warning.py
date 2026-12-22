"""What to say when the source may have changed while its task was being linked."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items

if TYPE_CHECKING:
    from tadu.provider import Provider

_UNCHECKED = "linked, but the source could not be checked again"


def adopted_source_warning(provider: Provider, source_id: str) -> str | None:
    """Ask once more: None while the source is still open."""
    try:
        state = provider_items(provider, (source_id,))[source_id].state
    except ProviderError as error:
        return f"{_UNCHECKED}: {error}"
    if state == "open":
        return None
    if state == "completed":
        return "the source was completed meanwhile; its task stays open"
    return f"{_UNCHECKED}: the provider says it is {state}"
