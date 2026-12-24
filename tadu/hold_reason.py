"""Why one card cannot start yet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_deferred import is_deferred

if TYPE_CHECKING:
    from collections.abc import Set as AbstractSet
    from datetime import date

    from tadu.card import Card


def hold_reason(
    card: Card, open_keys: AbstractSet[str], below: AbstractSet[str], today: date
) -> str | None:
    """`date`: its first day is ahead; `blocker`: a blocked_by task is open; `parent`: a parent waits.

    The first that applies, or None. `below` holds the keys under a deferred parent. A blocked_by
    target that is not in `open_keys` (closed long ago, or missing) does not block.
    """
    if is_deferred(card, today):
        return "date"
    if any(kind == "blocked_by" and key in open_keys for kind, key in card.item.extras.relations):
        return "blocker"
    return "parent" if card.item.key in below else None
