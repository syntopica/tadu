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
    below = deferred_family(cards, today)
    open_keys = {card.item.key for card in cards if card.item.state in " ~!"}
    # keys: id() of cards that live as long as `cards`; item keys may repeat across repositories
    return {
        id(card): reason
        for card in cards
        if (reason := hold_reason(card, open_keys, below, today)) is not None
    }
