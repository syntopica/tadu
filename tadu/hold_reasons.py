"""Why cards cannot start yet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.deferred_family import deferred_family
from tadu.is_deferred import is_deferred

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card


def hold_reasons(cards: tuple[Card, ...], today: date) -> dict[int, str]:
    """What holds a card back, by the card's `id()`; a card nothing holds back is not in it.

    `date`: its first day is ahead. `blocker`: a blocked_by task is open; a target that is not
    among the cards (closed long ago, or missing) does not block. `parent`: a parent, at any depth,
    is deferred. The first that applies, in that order.
    """
    below = deferred_family(cards, today)
    open_keys = {card.item.key for card in cards if card.item.state in " ~!"}
    reasons: dict[int, str] = {}
    for card in cards:
        if is_deferred(card, today):
            reasons[id(card)] = "date"
        elif any(
            kind == "blocked_by" and key in open_keys for kind, key in card.item.extras.relations
        ):
            reasons[id(card)] = "blocker"
        elif card.item.key in below:
            reasons[id(card)] = "parent"
    return reasons
