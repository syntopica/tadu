"""The next command: what an agent can do now without a person."""

from __future__ import annotations

import json
import sys
from typing import TYPE_CHECKING

from tadu.args_scope import args_scope
from tadu.attention_scope import attention_scope
from tadu.card_json import card_json
from tadu.format_card_line import format_card_line
from tadu.next_cards import next_cards
from tadu.next_summary import next_summary
from tadu.print_problems import print_problems
from tadu.scope_short_keys import scope_short_keys
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_next(args: argparse.Namespace, today: date) -> int:
    """Print the tasks; stderr says what else is open and where to find it."""
    try:
        cards, problems, person = attention_scope(args, today)
    except WorkspaceError as error:
        print(f"tadu next: {error}", file=sys.stderr)
        return 2
    chosen = next_cards(cards, person, today)
    keys = scope_short_keys(args_scope(args), cards)
    for card in chosen:
        print(
            json.dumps(card_json(card), ensure_ascii=False)
            if args.json
            else format_card_line(card, keys[card.item.key])
        )
    summary = next_summary(cards, chosen, person, today)
    if summary:
        print(f"tadu next: {summary}", file=sys.stderr)
    print_problems("next", problems)
    return 0
