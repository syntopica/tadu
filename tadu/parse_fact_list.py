"""Parse a list of texts typed on the command line."""

from __future__ import annotations

import json

from tadu.fact_write_error import FactWriteError


def parse_fact_list(key: str, text: str) -> list[object]:
    """A JSON array when `text` starts with `[`, else a list of that one text."""
    if not text.startswith("["):
        return [text]
    try:
        parsed: list[object] = json.loads(text)
    except ValueError as error:
        raise FactWriteError((f"{key}: not a JSON array: {error}",)) from error
    return parsed
