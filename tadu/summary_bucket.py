"""Where the summary of `tadu next` counts an item it does not list."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.card_section import card_section
from tadu.check_is_due import check_is_due
from tadu.held_by import held_by

if TYPE_CHECKING:
    from datetime import date

    from tadu.card import Card


def summary_bucket(card: Card, person: str | None, today: date, held: str | None) -> str:
    """The key of one count in `BUCKET_WORDS`; `held` is the card's reason in `hold_reasons`.

    `chase` and `check` are what `inbox` lists: a waiting or later item whose day has not come is
    counted apart. What there is to do and nothing holds, `next` lists, except a direction.
    """
    if not held_by(card, person):
        return "others"
    section = card_section(card)
    if held is not None and (held == "date" or section == "do"):
        return held
    if section != "do" and check_is_due(card, today):
        return "blocked_due" if section == "blocked" else section
    return {"chase": "idle", "check": "kept", "do": "direction"}.get(section, section)
