"""What `tadu next` says about the open items it does not list."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from tadu.bucket_words import BUCKET_WORDS
from tadu.hold_reasons import hold_reasons
from tadu.inbox_cards import inbox_cards
from tadu.open_cards import open_cards
from tadu.summary_bucket import summary_bucket

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card


def next_summary(
    cards: tuple[Card, ...], chosen: list[Card], person: str | None, today: date
) -> str:
    """The counts and the command that lists those items, or "" when there is nothing to say."""
    taken, held = {id(card) for card in chosen}, hold_reasons(cards, today)
    counts = Counter(
        summary_bucket(card, person, today, held.get(id(card)))
        for card in open_cards(cards)
        if id(card) not in taken
    )
    left = ", ".join(f"{counts[key]} {words}" for key, words in BUCKET_WORDS.items() if counts[key])
    head = [] if chosen else ["nothing an agent can do alone"]
    if left:
        where = (
            "`tadu inbox` lists what waits on a person now"
            if inbox_cards(cards, person, today)
            else "`tadu list --open` lists them"
        )
        head.append(f"not for an agent alone: {left} ({where})")
    return "; ".join(head)
