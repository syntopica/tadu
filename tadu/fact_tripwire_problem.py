"""Check one tripwire pattern of a fact."""

from __future__ import annotations

import re


def fact_tripwire_problem(index: int, pattern: object) -> str | None:
    """A problem named `tripwires[i]`, or None when it compiles under IGNORECASE."""
    if not isinstance(pattern, str):
        return f"tripwires[{index}]: must be a string"
    try:
        re.compile(pattern, re.IGNORECASE)
    except re.error as error:
        return f"tripwires[{index}]: {error}"
    return None
