"""Whether a finding or check passes the filters of a list command."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.collection_in_scope import collection_in_scope

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def record_matches(
    args: argparse.Namespace, collection: FactCollection, record: dict[str, object]
) -> bool:
    """In the scope of `--dir`, and of the topic, subject and person asked for."""
    persons = record.get("persons")
    return (
        collection_in_scope(collection, Path(args.dir))
        and args.topic in (None, record["topic"])
        and args.subject in (None, record["subject"])
        and (args.person is None or (isinstance(persons, list) and args.person in persons))
    )
