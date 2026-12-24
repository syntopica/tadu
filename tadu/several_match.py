"""Say that a prefix names more than one task."""

from __future__ import annotations

from tadu.short_keys import short_keys


def several_match(ids: list[str], noun: str) -> str:
    """The candidates, each as short as it can be told apart, and what to do about it."""
    return f"matches several {noun}: {', '.join(short_keys(tuple(ids)).values())}; give more characters"
