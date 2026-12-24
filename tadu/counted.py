"""A number with its noun."""

from __future__ import annotations


def counted(number: int, noun: str, plural: str | None = None) -> str:
    """`1 task`, `2 tasks`; `plural` is for a noun that does not just take an s."""
    return f"{number} {noun if number == 1 else plural or noun + 's'}"
