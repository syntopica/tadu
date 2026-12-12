"""The fact add command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_new_fact import build_new_fact
from tadu.print_fact_saved import print_fact_saved
from tadu.print_similar_facts import print_similar_facts
from tadu.save_fact import save_fact

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_fact_add(args: argparse.Namespace, collection: FactCollection) -> int:
    """Claim a fact, listing facts with its subject and predicate first; `args.today` is today."""
    fact = build_new_fact(args, collection, args.today)
    print_similar_facts(collection, fact, args.today)
    path = save_fact(collection, fact, previous=None, write=args.write)
    print_fact_saved("add", path, write=args.write)
    return 0
