"""The open cards that can start now."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.hold_reasons import hold_reasons
from tadu.is_direction_card import is_direction_card
from tadu.priority_rank import priority_rank

if TYPE_CHECKING:
    from tadu.card import Card


def ready_cards(
    cards: tuple[Card, ...], today: date, *, with_deferred_children: bool = False
) -> tuple[Card, ...]:
    """Pending and in-progress cards nothing holds back, whoever acts on them.

    Most urgent first, then nearest due date, then title. A waiting item (someone else acts) and a
    later one (not now) cannot start, and a direction is a goal, not work. The children of a
    deferred parent are left out unless `with_deferred_children`.
    """
    held = hold_reasons(cards, today)
    allowed = {None, "parent"} if with_deferred_children else {None}
    kept = [
        card
        for card in cards
        if card.item.state in " ~"
        and card.item.fields.kind not in ("waiting", "later")
        and held.get(id(card)) in allowed
        and not is_direction_card(card)
    ]
    return tuple(
        sorted(
            kept,
            key=lambda card: (
                priority_rank(card.item.fields.priority),
                card.item.fields.due or date.max,
                card.item.title,
            ),
        )
    )
