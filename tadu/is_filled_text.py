"""Whether a value is a string with something in it."""

from __future__ import annotations


def is_filled_text(value: object) -> bool:
    """True for a string that is not blank."""
    return isinstance(value, str) and bool(value.strip())
