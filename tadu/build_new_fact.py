"""Build the claimed fact `tadu fact add` describes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_source_from_args import fact_source_from_args
from tadu.new_fact_id import new_fact_id
from tadu.parse_collection_value import parse_collection_value

if TYPE_CHECKING:
    import argparse
    from datetime import date

    from tadu.fact_collection import FactCollection


def build_new_fact(
    args: argparse.Namespace, collection: FactCollection, today: date
) -> dict[str, object]:
    """A claimed fact from the arguments, created today; FactWriteError for a value or file."""
    fact: dict[str, object] = {
        "tadu": 2,
        "id": new_fact_id(),
        "record": "fact",
        "title": args.title,
        "state": "claimed",
        "topic": args.topic,
        "subject": args.subject,
        "predicate": args.predicate,
        "value": parse_collection_value(collection, args.predicate, args.value),
        "as_of": args.as_of,
        "statement": list(args.statement),
        "created": today.isoformat(),
        "created_by": args.by,
    }
    source = fact_source_from_args(args, args.source_kind, collection)
    if source is not None:
        fact["sources"] = [source]
    if args.supersedes:
        fact["supersedes"] = args.supersedes
    return fact
