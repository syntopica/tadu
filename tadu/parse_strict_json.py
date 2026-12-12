"""Parse JSON, refusing duplicate keys, NaN, Infinity and floats."""

from __future__ import annotations

import json

from tadu.strict_json_constant import strict_json_constant
from tadu.strict_json_float import strict_json_float
from tadu.strict_json_object import strict_json_object


def parse_strict_json(text: str) -> object:
    """Return the parsed JSON, or raise StrictJsonError."""
    return json.loads(
        text,
        object_pairs_hook=strict_json_object,
        parse_constant=strict_json_constant,
        parse_float=strict_json_float,
    )
