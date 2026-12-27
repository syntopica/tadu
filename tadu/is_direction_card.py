"""Tell whether a card is an open direction of a task backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.todo_layout import TASK_SUFFIX

if TYPE_CHECKING:
    from tadu.card import Card


def is_direction_card(card: Card) -> bool:
    """True for a goal a person set: it is not work to start, its children are.

    Only tasks have the label's meaning; a `Labels:` line of TODO.md is a free word.
    """
    item = card.item
    return (
        "direction" in item.fields.labels
        and item.path.endswith(TASK_SUFFIX)
        and item.state in " ~!"
        and item.fields.kind != "later"
    )
