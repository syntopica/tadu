"""Index the facts of every collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_index import FactIndex
from tadu.is_fact_id import is_fact_id
from tadu.read_fact_files import read_fact_files

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def build_fact_index(collections: tuple[FactCollection, ...]) -> FactIndex:
    """Key facts by id (first path wins; unreadable or id-less files are left to doctor)."""
    facts: dict[str, tuple[FactCollection, dict[str, object]]] = {}
    for collection in collections:
        for file in read_fact_files(collection):
            fact_id = str(file.data.get("id")) if file.data is not None else ""
            if file.data is not None and is_fact_id(fact_id) and fact_id not in facts:
                # keys: a duplicate id is refused by the check above; doctor reports it
                facts[fact_id] = (collection, file.data)
    found: dict[str, list[str]] = {}
    for fact_id, (_, data) in facts.items():
        target = data.get("supersedes")
        if data.get("state") == "verified" and isinstance(target, str):
            # keys: ids are unique in `facts`, and a list collects each successor
            found.setdefault(target, []).append(fact_id)
    return FactIndex(collections, facts, {k: tuple(sorted(v)) for k, v in found.items()})
