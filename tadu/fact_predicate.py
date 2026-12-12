"""One predicate a fact collection declares."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FactPredicate:
    """Its value type, the allowed `values` of an enum, and its own staleness limit in days."""

    value_type: str
    values: tuple[str, ...]
    stale_after_days: int | None
