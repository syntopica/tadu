"""Ask each provider once about all of its sources."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_items_each import provider_items_each
from tadu.split_source import split_source

if TYPE_CHECKING:
    from tadu.provider import Provider
    from tadu.provider_item import ProviderItem


def source_items(
    sources: tuple[str, ...], providers: dict[str, Provider]
) -> dict[str, ProviderItem | str]:
    """By source, the item or why there is none."""
    wanted: dict[str, list[str]] = {}
    for source in sources:
        name, source_id = split_source(source)
        wanted.setdefault(name, []).append(source_id)
    found: dict[str, ProviderItem | str] = {}
    for name, ids in wanted.items():
        answers: dict[str, ProviderItem | str] = (
            provider_items_each(providers[name], tuple(ids))
            if name in providers
            # keys: one reason for every ID, and an ID repeated is one source
            else dict.fromkeys(ids, f"no provider {name} in [providers] of your config.toml")
        )
        # keys: a name and an ID make one source
        found |= {f"{name}:{source_id}": answer for source_id, answer in answers.items()}
    return found
