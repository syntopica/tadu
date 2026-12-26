"""The fact summary `prime` prints for each collection."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.build_record_index import build_record_index
from tadu.fact_status import fact_status
from tadu.ordered_reads import ordered_reads
from tadu.prime_assessment_line import prime_assessment_line
from tadu.prime_record_line import prime_record_line
from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path


def prime_fact_lines(tops: tuple[Path, ...], today: date) -> tuple[str, ...]:
    """Per collection of the checkouts `tops`, by directory: its counts and the read commands."""
    lines = []
    loaded = ordered_reads(repository_collections, tops)
    for top, (collections, _) in zip(tops, loaded, strict=True):
        index = build_fact_index(collections)
        records = build_record_index(index)
        for collection in sorted(collections, key=lambda c: c.directory):
            counts = Counter(
                fact_status(index, fact_id, today)
                for fact_id, (owner, _) in index.facts.items()
                if owner is collection
            )
            where = collection.directory.relative_to(top).as_posix()
            # path-name: the collection's display name, not an identity
            label = collection.name
            lines.append(
                f"Facts {label} ({where}): {counts['current']} current, "
                f"{counts['retracted']} retracted, {counts['stale']} stale, "
                f"{counts['claimed']} claimed. Read them with "
                f"`tadu fact list --current --dir {where}`; "
                "state a fact only from that list, with its citation."
            )
            about = (
                prime_record_line(collection, where, records, today),
                prime_assessment_line(collection, where),
            )
            lines += [line for line in about if line]
    return tuple(lines)
