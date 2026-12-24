"""Load the cards `tadu show` looks its key up in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.args_scope import args_scope
from tadu.cards_by_key import cards_by_key
from tadu.history_days import history_days
from tadu.load_cards import load_cards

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

    When the key names nothing in the window, everything ever closed is read, so an item closed
    long ago is found too.
    """
    everything = history_days(today)
    loaded = load_cards(args_scope(args), everything if history else args.done_days, today)
    if history or cards_by_key(loaded[0], args.key):
        return loaded
    return load_cards(args_scope(args), everything, today)
