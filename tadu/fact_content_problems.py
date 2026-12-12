"""Check what a fact says against its collection's declarations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_tripwire_problem import fact_tripwire_problem
from tadu.fact_value_problem import fact_value_problem
from tadu.is_fact_date import is_fact_date
from tadu.label_pattern import LABEL_PATTERN

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection

_STATES = ("claimed", "verified", "refuted", "dropped")


def fact_content_problems(fact: dict[str, object], collection: FactCollection) -> tuple[str, ...]:
    """Problems named by key: state, topic, subject, predicate, value, dates, tripwires."""
    out: list[str] = []
    if "state" in fact and fact["state"] not in _STATES:
        out.append(f"state: must be one of {', '.join(_STATES)}")
    if "record" in fact and fact["record"] != "fact":
        out.append("record: must be fact")
    topic = fact.get("topic")
    if "topic" in fact and not (isinstance(topic, str) and topic in collection.topics):
        out.append("topic: not declared in the collection")
    subject = fact.get("subject")
    if "subject" in fact and not (isinstance(subject, str) and LABEL_PATTERN.fullmatch(subject)):
        out.append("subject: must be a slug: lowercase letters, digits and hyphens")
    name = fact.get("predicate")
    predicate = collection.predicates.get(name) if isinstance(name, str) else None
    if "predicate" in fact and predicate is None:
        out.append("predicate: not declared in the collection")
    value = fact.get("value")
    problem = fact_value_problem(value, predicate) if predicate else None
    out += [problem] if problem else []
    if "value" in fact and value is None and not (fact.get("supersedes") and fact.get("sources")):
        out.append("value: null needs supersedes and sources")
    out += [
        f"{k}: must be a real day YYYY-MM-DD"
        for k in ("as_of", "review_after", "created")
        if k in fact and not is_fact_date(fact[k])
    ]
    tripwires = fact.get("tripwires", [])
    if not isinstance(tripwires, list):
        return (*out, "tripwires: must be a list")
    return (*out, *(p for i, t in enumerate(tripwires) if (p := fact_tripwire_problem(i, t))))
