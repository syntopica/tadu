"""Check a proposed `fact set` against the old fact."""

from __future__ import annotations

from tadu.fact_settable_keys import FACT_SETTABLE_KEYS


def fact_set_problems(old: dict[str, object], changes: dict[str, object]) -> tuple[str, ...]:
    """Problems naming each key `set` may not change, or that the fact is not claimed."""
    if old.get("state") != "claimed":
        return (f"state: only a claimed fact can be set, this one is {old.get('state')}",)
    return tuple(f"{k}: cannot be set" for k in changes if k not in FACT_SETTABLE_KEYS)
