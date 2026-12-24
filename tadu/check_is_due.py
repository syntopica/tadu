"""Whether the day to look at an open item has come."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.card_section import card_section

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card


def check_is_due(card: Card, today: date) -> bool:
    """True once its `Check on:` day has come, or the deadline of a waiting or later item."""
    fields = card.item.fields
    days = [fields.check_on]
    if card_section(card) in ("chase", "check"):
        days.append(fields.due)
    return any(day is not None and day <= today for day in days)
