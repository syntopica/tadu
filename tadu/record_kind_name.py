"""The kind of record an id names."""

from __future__ import annotations

_KINDS = {"f": "fact", "n": "finding", "c": "check"}


def record_kind_name(record_id: str) -> str:
    """`fact`, `finding` or `check`, by the prefix of the full id."""
    return _KINDS[record_id[0]]
