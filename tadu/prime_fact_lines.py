"""The fact summary `prime` prints for each collection."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_status import fact_status
from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path


def prime_fact_lines(tops: tuple[Path, ...], today: date) -> tuple[str, ...]:
    """One line per collection of the checkouts `tops`, by directory: its counts and the read command."""
    lines = []
    for top in tops:
        collections, _ = repository_collections(top)
        index = build_fact_index(collections)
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
    return tuple(lines)
