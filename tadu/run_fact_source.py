"""The fact source command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_source_from_args import fact_source_from_args
from tadu.fact_target import fact_target
from tadu.fact_write_error import FactWriteError
from tadu.placed_source import placed_source
from tadu.print_fact_saved import print_fact_saved
from tadu.save_fact import save_fact

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_fact_source(args: argparse.Namespace, collection: FactCollection) -> int:
    """Add one source to a claimed fact, or replace one, computing the hash of its file."""
    fact, previous, before = fact_target(collection, args.fact_id)
    if fact.get("state") != "claimed":
        msg = (
            f"state: the sources of a claimed fact only can change, this one is {fact.get('state')}"
        )
        raise FactWriteError((msg,))
    source = fact_source_from_args(args, args.source_kind, collection)
    current = fact.get("sources")
    sources = placed_source(current if isinstance(current, list) else [], source, args.replace)
    path = save_fact(
        collection, {**fact, "sources": sources}, previous=previous, write=args.write, before=before
    )
    print_fact_saved("source", path, write=args.write)
    return 0
