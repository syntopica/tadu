"""The keys a fact collection manifest may hold, besides `x-` keys."""

from __future__ import annotations

FACT_MANIFEST_KEYS = (
    "tadu",
    "record",
    "name",
    "topics",
    "predicates",
    "claimed_stale_after_days",
    "evidence_roots",
    "scan",
    "scan_exclude",
    "persons",
    "person_rules",
)
