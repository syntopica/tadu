"""Split one word of `finding set` or `check set`."""

from __future__ import annotations

import re

from tadu.fact_usage_error import FactUsageError

_CHANGE = re.compile(r"(x-[a-z0-9_-]*[a-z0-9_]|[a-z_]+)(\+=|-=|=)(.*)", re.DOTALL)


def parse_record_change(word: str) -> tuple[str, str, str]:
    """The key, `=`, `+=` or `-=`, and the text; FactUsageError for any other word."""
    found = _CHANGE.fullmatch(word)
    if found is None:
        msg = f"{word!r} is not key=value, key+=value or key-=value"
        raise FactUsageError(msg)
    return found[1], found[2], found[3]
