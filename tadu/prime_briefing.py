"""Render a bounded backlog briefing from already-loaded cards."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.counted import counted
from tadu.format_card_line import format_card_line
from tadu.inbox_cards import inbox_cards
from tadu.next_cards import next_cards
from tadu.open_cards import open_cards
from tadu.prime_workflow import prime_workflow
from tadu.scope_short_keys import scope_short_keys
from tadu.urgent_cards import urgent_cards

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card
    from tadu.scope import Scope


def prime_briefing(  # noqa: PLR0913 - what one briefing is made of
    cards: tuple[Card, ...], person: str | None, today: date, *, scope: Scope, tasks: bool
) -> str:
    """Show at most five next tasks, the counts and the workflow, `tasks` for a task backlog's.

    `scope` is what the cards were loaded from.
    """
    chosen = next_cards(cards, person, today)
    keys = scope_short_keys(scope, cards)
    shown = 5
    lines = [
        f"Open: {counted(len(open_cards(cards)), 'item')}.",
        f"Next for an agent ({len(chosen)}, `tadu next`):",
        *(f"  {format_card_line(card, keys[card.item.key])}" for card in chosen[:shown]),
    ]
    if len(chosen) > shown:
        lines.append(f"  and {len(chosen) - shown} more")
    lines.extend(
        (
            f"Waiting on a person: {len(inbox_cards(cards, person, today))} (`tadu inbox`).",
            f"Urgent or due by tomorrow: {len(urgent_cards(cards, today, 1))} (`tadu urgent`).",
            "Workflow (every command is a dry run until --write):",
            *(f"- {line}" for line in prime_workflow(tasks=tasks)),
        )
    )
    return "\n".join(lines)
