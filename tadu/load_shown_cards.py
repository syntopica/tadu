"""Load the cards `tadu show` looks its key up in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.args_scope import args_scope
from tadu.cards_by_key import cards_by_key
from tadu.history_days import history_days
from tadu.load_cards import load_cards
from tadu.scope_task_ids import scope_task_ids

if TYPE_CHECKING:
    import argparse
    from datetime import date

    from tadu.card import Card
    from tadu.local_config import LocalConfig
    from tadu.scan_problem import ScanProblem


def load_shown_cards(
    args: argparse.Namespace, today: date, *, history: bool
) -> tuple[tuple[Card, ...], tuple[ScanProblem, ...], LocalConfig | None]:
    """What load_cards gives for the --done-days window, or for all days with `history`.

    When the key names nothing in the window, or a prefix also names a task left out of it,
    everything ever closed is read: an item closed long ago is found, and makes a prefix ambiguous.
    """
    scope, everything = args_scope(args), history_days(today)
    loaded = load_cards(scope, everything if history else args.done_days, today)
    if history:
        return loaded
    found = {card.item.key for card in cards_by_key(loaded[0], args.key)}
    # an id that is a whole key names one task, whatever else starts with it
    prefix = args.key.rpartition(":")[2]
    if found and (found == {prefix} or not prefix.startswith("t-")):
        return loaded
    if found and all(i in found for i in scope_task_ids(scope) if i.startswith(prefix)):
        return loaded
    return load_cards(scope, everything, today)
