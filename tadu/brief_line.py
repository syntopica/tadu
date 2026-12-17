"""Keep a stored value on one line of a brief."""

from __future__ import annotations


def brief_line(value: object) -> str:
    """Its words on one line: a value with line breaks cannot forge a line of the brief."""
    return " ".join(str(value).split())
