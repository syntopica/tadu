"""The fact list command."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_line import fact_line
from tadu.fact_status import fact_status
from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    import argparse
    from pathlib import Path

_DEFAULT = ("current", "retracted", "claimed")
_BY_FLAG = {"current": ("current", "retracted"), "stale": ("stale",), "claimed": ("claimed",)}


def run_fact_list(args: argparse.Namespace, top: Path) -> int:
    """Print the facts of every collection of the checkout, by topic, subject, predicate, date.

    Without a status option: current (a retraction labelled `retracted`) and claimed.
    `--current` also shows retractions. `--json` prints the stored objects plus `status`, by id.
    """
    index = build_fact_index(repository_collections(top))
    chosen = tuple(s for flag, found in _BY_FLAG.items() if getattr(args, flag) for s in found)
    wanted = chosen or _DEFAULT
    rows = [
        (fact_id, fact_status(index, fact_id, args.today), fact)
        for fact_id, (_, fact) in sorted(index.facts.items())
        if args.topic in (None, fact.get("topic")) and args.subject in (None, fact.get("subject"))
    ]
    rows = [r for r in rows if r[1] in wanted]
    if args.json:
        print(json.dumps([{**fact, "status": status} for _, status, fact in rows], indent=2))
        return 0
    order = ("topic", "subject", "predicate", "as_of")
    rows.sort(key=lambda r: tuple(str(r[2].get(k)) for k in order))
    for fact_id, status, fact in rows:
        print(fact_line(fact_id, status, fact))
    return 0
