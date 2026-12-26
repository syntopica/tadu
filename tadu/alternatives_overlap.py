"""Whether two alternatives of a parsed regular expression can start with the same character."""

from __future__ import annotations

from re import _constants as constants  # type: ignore[attr-defined]
from typing import Any


def alternatives_overlap(alternatives: list[Any]) -> bool:  # type: ignore[explicit-any]
    """True unless each alternative starts with a literal of its own, whatever the case.

    Python's parser takes a shared start out, so `a|aa` arrives as `a` and then nothing or `a`:
    an empty alternative counts as an overlap. One that starts with a set, a group or an anchor
    counts too, because telling its characters apart is not worth it here.
    """
    starts = [tuple(tree[0]) if len(tree) else (None, None) for tree in alternatives]
    if any(op is not constants.LITERAL for op, _ in starts):
        return True
    return len({chr(code).casefold() for _, code in starts}) < len(starts)
