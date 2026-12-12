"""Whether a glob is usable relative to a checkout root."""

from __future__ import annotations


def valid_glob(pattern: str) -> bool:
    """True for a non-empty, relative pattern with no `..` segment and no `~`."""
    return bool(pattern) and pattern[0] not in "/~" and ".." not in pattern.split("/")
