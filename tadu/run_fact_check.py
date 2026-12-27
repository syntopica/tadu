"""The fact check command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_source import check_source
from tadu.fact_check_line import fact_check_line
from tadu.fact_target import fact_target

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_fact_check(args: argparse.Namespace, collection: FactCollection) -> int:
    """Print each source's hash and quote check; nothing is written."""
    fact, _, _ = fact_target(collection, args.fact_id, split=True)
    sources = fact.get("sources")
    listed = sources if isinstance(sources, list) else []
    checked = [(i, s) for i, s in enumerate(listed) if isinstance(s, dict)]
    for index, source in checked:
        print(fact_check_line(index, source, check_source(collection, source)))
    if not checked:
        print("tadu fact check: no sources")
    return 0
