"""Tell a text that can be read as a whole number."""

from __future__ import annotations

# Python refuses to convert more than 4300 digits, and no number tadu takes has this many
MAX_DIGITS = 18


def is_short_number(text: str) -> bool:
    """True for 1 to 18 decimal digits and nothing else."""
    return text.isdecimal() and len(text) <= MAX_DIGITS
