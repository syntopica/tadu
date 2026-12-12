"""Parse a list of texts typed on the command line."""

from __future__ import annotations

from typing import cast

from tadu.fact_write_error import FactWriteError
from tadu.is_fact_id import is_fact_id
from tadu.is_filled_text import is_filled_text
from tadu.parse_strict_json import parse_strict_json


def parse_fact_list(key: str, text: str) -> list[object]:
    """A JSON array of non-blank strings when `text` starts with `[`, else a list of that text.

    `related` holds fact ids. FactWriteError for anything else.
    """
    if not text.startswith("["):
        return [text]
    try:
        parsed = parse_strict_json(text)
    except ValueError as error:
        raise FactWriteError((f"{key}: not a JSON array of strings: {error}",)) from error
    items = cast("list[object]", parsed)  # starting with [, valid JSON is an array
    check = is_fact_id if key == "related" else is_filled_text
    if not all(check(item) for item in items):
        what = "fact ids" if key == "related" else "non-blank strings"
        raise FactWriteError((f"{key}: must be a list of {what}",))
    return items
