"""The order of a fact file's keys, as the field table lists them."""

from __future__ import annotations

FACT_KEY_ORDER: tuple[str, ...] = (
    "tadu",
    "id",
    "record",
    "title",
    "state",
    "topic",
    "subject",
    "predicate",
    "value",
    "as_of",
    "review_after",
    "statement",
    "sources",
    "supersedes",
    "related",
    "tripwires",
    "notes",
    "links",
    "created",
    "created_by",
    "verified",
    "verified_by",
    "seal",
    "closed",
    "resolution",
)
