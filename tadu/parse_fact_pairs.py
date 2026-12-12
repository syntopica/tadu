"""Split `key=value` words."""

from __future__ import annotations

from tadu.fact_usage_error import FactUsageError


def parse_fact_pairs(words: list[str]) -> dict[str, str]:
    """Each word's key and text, split at the first `=`; FactUsageError for a word without one."""
    pairs: dict[str, str] = {}
    for word in words:
        key, equals, text = word.partition("=")
        if not equals:
            msg = f"{word!r} is not key=value"
            raise FactUsageError(msg)
        # keys: a repeated key keeps the last text, as a later option does
        pairs[key] = text
    return pairs
