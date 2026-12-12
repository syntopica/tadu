"""The keys of a fact that hold a list of texts."""

from __future__ import annotations

FACT_LIST_KEYS: frozenset[str] = frozenset({"statement", "related", "tripwires", "notes", "links"})
