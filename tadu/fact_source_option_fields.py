"""Every field some kind of source takes from the command line."""

from __future__ import annotations

from tadu.fact_source_options import FACT_SOURCE_OPTIONS

FACT_SOURCE_OPTION_FIELDS: tuple[str, ...] = tuple(
    # keys: fromkeys keeps each field once, in first-seen order
    dict.fromkeys(field for fields in FACT_SOURCE_OPTIONS.values() for field in fields)
)
