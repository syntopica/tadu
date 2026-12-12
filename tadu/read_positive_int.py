"""Read a positive whole number from a manifest."""

from __future__ import annotations


def read_positive_int(raw: object, key: str, problems: list[str]) -> int | None:
    """`raw` when it is an int above zero, else None with a problem named after `key`."""
    if isinstance(raw, int) and not isinstance(raw, bool) and raw > 0:
        return raw
    problems.append(f"{key}: must be a positive whole number")
    return None
