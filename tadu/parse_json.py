"""Parse JSON, refusing what is nested too deeply to work with."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

MAX_JSON_DEPTH = 200


def parse_json(text: str, loads: Callable[[str], object] = json.loads) -> object:
    """What `loads` makes of the text; ValueError for text that is not JSON or is nested too deeply.

    How deep Python can decode, walk and write JSON differs per version and thread, and beyond it
    comes a RecursionError that no reader expects. A limit well below is the same everywhere.
    """
    msg = f"nested deeper than {MAX_JSON_DEPTH} levels"
    try:
        value = loads(text)
    except RecursionError as error:
        raise ValueError(msg) from error
    if text.count("[") + text.count("{") <= MAX_JSON_DEPTH:
        return value
    level = [value]
    for _ in range(MAX_JSON_DEPTH):
        level = [
            child
            for item in level
            for child in (
                item.values() if isinstance(item, dict) else item if isinstance(item, list) else ()
            )
            if isinstance(child, dict | list)
        ]
        if not level:
            return value
    raise ValueError(msg)
