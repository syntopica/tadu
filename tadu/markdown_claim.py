"""The claim command on a TODO.md backlog."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.claim_refusal import claim_refusal
from tadu.iso_date import iso_date
from tadu.mark_request import MarkRequest
from tadu.open_card import open_card
from tadu.plan_mark import plan_mark
from tadu.run_todo_change import run_todo_change

if TYPE_CHECKING:
    import argparse
    from datetime import date

STATES = {" ": "pending", "~": "in_progress", "!": "blocked"}


def markdown_claim(args: argparse.Namespace, today: date) -> int:
    """Mark the item --id names in progress, with --as among its assignees; exit 2 when refused.

    The item is refused as a task would be (see claim_refusal), its Not before: standing for
    defer_until; --force takes over someone else's item and makes --as its only assignee.
    """
    who = args.who

    def plan() -> tuple[str, str, int] | None:
        # under the lock: the card and its line hold only until another command writes
        card = open_card("claim", args, today)
        if card is None:
            return None
        fields = card.item.fields
        task: dict[str, object] = {
            "state": STATES[card.item.state],
            "assignees": list(fields.assignees),
            "defer_until": iso_date(fields.not_before),
        }
        refusal = claim_refusal(Path(args.path), task, args, today)
        if refusal is not None:
            print(f"tadu claim: {card.item.key}: {refusal}", file=sys.stderr)
            return None
        others = () if args.force else fields.assignees
        team = [*others, *([] if who in others else [who])]
        request = MarkRequest("~", None, (("Assignees", ", ".join(team)),))
        return plan_mark(Path(args.path), card.item.line - 1, request)

    verbs = (f"would claim for {who}", f"claimed for {who}")
    return run_todo_change(Path(args.path), plan, verbs, write=args.write)
