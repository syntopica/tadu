"""Check one tripwire pattern of a fact."""

from __future__ import annotations

import re

from tadu.has_nested_quantifier import has_nested_quantifier


def fact_tripwire_problem(index: int, pattern: object) -> str | None:
    """A problem named `tripwires[i]`, or None when it compiles under IGNORECASE and cannot hang.

    A repeated group that holds a repeat or alternatives that can start alike, as in `(a+)+$`, can take exponential time on a line
    that almost matches, so it is refused.
    """
    if not isinstance(pattern, str):
        return f"tripwires[{index}]: must be a string"
    try:
        re.compile(pattern, re.IGNORECASE)
    except (re.error, OverflowError) as error:
        return f"tripwires[{index}]: {error}"
    if has_nested_quantifier(pattern):
        return (
            f"tripwires[{index}]: a repeated group holds a repeat or alternatives that can start "
            "alike, or a repeat follows its like (a*a*), and can hang the scan; use a possessive quantifier (a++) or an atomic group (?>a+)"
        )
    return None
