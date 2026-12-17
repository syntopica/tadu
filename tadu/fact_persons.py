"""Whom a fact is about, by its collection's rules."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def fact_persons(collection: FactCollection, fact: dict[str, object]) -> tuple[str, ...]:
    """The persons of every rule whose pattern is in `<topic>/<subject>`, sorted. Never stored."""
    about = f"{fact.get('topic')}/{fact.get('subject')}"
    rules = (rule for rule in collection.person_rules if rule.match.search(about))
    return tuple(sorted({person for rule in rules for person in rule.persons}))
