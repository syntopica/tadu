"""Tell a single line of text."""

from __future__ import annotations


def is_one_line(value: str) -> bool:
    """True when the text holds no line break of any kind, at its end neither."""
    return len(f"{value}x".splitlines()) == 1
