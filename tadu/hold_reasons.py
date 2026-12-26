"""Why cards cannot start yet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.deferred_family import deferred_family
from tadu.hold_reason import hold_reason

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card


def hold_reasons(cards: tuple[Card, ...], today: date) -> dict[int, str]:
    """The `hold_reason` of each card held back, by the card's `id()`."""
    groups: dict[str, list[Card]] = {}
    for card in cards:
        groups.setdefault(card.repository, []).append(card)
    held: dict[int, str] = {}
    for group in groups.values():
        below = deferred_family(tuple(group), today)
        open_keys = {card.item.key for card in group if card.item.state in " ~!"}
        for card in group:
            if (reason := hold_reason(card, open_keys, below, today)) is not None:
                # keys: id() of cards that live as long as `cards`; item keys may repeat across
                # repositories
                held[id(card)] = reason
    return held
