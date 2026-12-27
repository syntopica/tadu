"""Shorten the keys of loaded cards so each still names one task of the scope."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.scope_task_ids import scope_task_ids
from tadu.short_keys import short_keys

if TYPE_CHECKING:
    from tadu.card import Card
    from tadu.scope import Scope


def scope_short_keys(scope: Scope, cards: tuple[Card, ...]) -> dict[str, str]:
    """Each card's key as short_keys gives it, told apart from the tasks that were not loaded too."""
    return short_keys((*(card.item.key for card in cards), *scope_task_ids(scope)))
