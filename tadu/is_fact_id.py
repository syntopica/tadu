"""Whether a value is a well-formed fact id."""

from __future__ import annotations

from tadu.fact_id_pattern import FACT_ID_PATTERN


def is_fact_id(value: object) -> bool:
    """True for f- and a lowercase UUID4; `fullmatch` refuses a trailing newline."""
    return isinstance(value, str) and FACT_ID_PATTERN.fullmatch(value) is not None
