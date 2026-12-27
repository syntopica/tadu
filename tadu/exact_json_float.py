"""Refuse a JSON number a rewrite would change."""

from __future__ import annotations

from decimal import Decimal


def exact_json_float(text: str) -> float:
    """The number; ValueError when a float does not hold it, as writing it back would round it."""
    value = float(text)
    if Decimal(text) != Decimal(repr(value)):
        msg = f"the number {text} would be written as {value!r}; keep it as text"
        raise ValueError(msg)
    return value
