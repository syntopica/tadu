"""Check the topic and persons a record names against its collection's manifest."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def record_declared_problems(
    record: dict[str, object], collection: FactCollection
) -> tuple[str, ...]:
    """Each name the manifest does not declare; `favours` may also be `neutral`."""
    out = []
    if "topic" in record and str(record["topic"]) not in collection.topics:
        out.append("topic: not declared in the collection")
    persons = record.get("persons")
    out += [
        f"persons: {p} is not declared in the collection"
        for p in (persons if isinstance(persons, list) else ())
        if str(p) not in collection.persons
    ]
    if "favours" in record and str(record["favours"]) not in (*collection.persons, "neutral"):
        out.append("favours: must be neutral or a person declared in the collection")
    return tuple(out)
