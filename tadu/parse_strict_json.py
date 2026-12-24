"""Parse JSON, refusing duplicate keys, NaN, Infinity and floats."""

from __future__ import annotations

import json
from functools import partial

from tadu.parse_json import parse_json
from tadu.strict_json_constant import strict_json_constant
from tadu.strict_json_float import strict_json_float
from tadu.strict_json_object import strict_json_object

_LOADS = partial(
    json.loads,
    object_pairs_hook=strict_json_object,
    parse_constant=strict_json_constant,
    parse_float=strict_json_float,
)


def parse_strict_json(text: str) -> object:
    """Return the parsed JSON, or raise a ValueError: StrictJsonError for what only the strict rules refuse."""
    return parse_json(text, _LOADS)
