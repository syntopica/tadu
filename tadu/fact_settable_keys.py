"""The keys `fact set` may change on a claimed fact."""

from __future__ import annotations

FACT_SETTABLE_KEYS: frozenset[str] = frozenset(
    {
        "title",
        "topic",
        "subject",
        "predicate",
        "value",
        "as_of",
        "review_after",
        "statement",
        "supersedes",
        "related",
        "tripwires",
        "notes",
        "links",
    }
)
