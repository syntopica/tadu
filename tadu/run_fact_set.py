"""The fact set command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.apply_fact_changes import apply_fact_changes
from tadu.fact_set_problems import fact_set_problems
from tadu.fact_target import fact_target
from tadu.fact_write_error import FactWriteError
from tadu.parse_fact_pairs import parse_fact_pairs
from tadu.print_fact_saved import print_fact_saved
from tadu.save_fact import save_fact

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_fact_set(args: argparse.Namespace, collection: FactCollection) -> int:
    """Change keys of a claimed fact; list keys take a JSON array or one text."""
    fact, previous, before = fact_target(collection, args.fact_id)
    pairs = parse_fact_pairs(args.changes)
    problems = fact_set_problems(fact, dict(pairs))
    if problems:
        raise FactWriteError(problems)
    changed = apply_fact_changes(collection, fact, pairs)
    path = save_fact(collection, changed, previous=previous, write=args.write, before=before)
    print_fact_saved("set", path, write=args.write)
    return 0
