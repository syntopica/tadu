"""The keys of each kind of record that its fingerprint covers."""

from __future__ import annotations

FINGERPRINT_KEYS: dict[str, tuple[str, ...]] = {
    "fact": ("title", "subject", "predicate", "value", "as_of", "statement", "sources"),
    "finding": ("subject", "statement", "strength", "favours", "missing", "correction"),
    "check": ("subject", "question", "how", "status", "result", "evidence"),
}
