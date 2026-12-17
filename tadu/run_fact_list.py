"""The fact list command."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.collection_in_scope import collection_in_scope
from tadu.fact_line import fact_line
from tadu.fact_persons import fact_persons
from tadu.fact_status import fact_status
from tadu.repository_fact_index import repository_fact_index

if TYPE_CHECKING:
    import argparse

_DEFAULT = ("current", "stale", "retracted", "claimed")
_BY_FLAG = {
    "current": ("current", "stale", "retracted"),
    "stale": ("stale",),
    "claimed": ("claimed",),
}


def run_fact_list(args: argparse.Namespace, top: Path) -> int:
    """Print the facts by topic, subject, predicate, date; of one collection when `--dir` is one.

    Without a status option: current (a stale or retracted one labelled so) and claimed.
    `--current` is the same without claimed facts. `--json` prints the stored objects plus `status`, by id.
    """
    index = repository_fact_index(top)
    chosen = tuple(s for flag, found in _BY_FLAG.items() if getattr(args, flag) for s in found)
    wanted = chosen or _DEFAULT
    rows = [
        (fact_id, fact_status(index, fact_id, args.today), fact)
        for fact_id, (owner, fact) in sorted(index.facts.items())
        if collection_in_scope(owner, Path(args.dir))
        and (args.person is None or args.person in fact_persons(owner, fact))
        and args.topic in (None, fact.get("topic"))
        and args.subject in (None, fact.get("subject"))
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
