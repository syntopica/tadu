"""Parse the JSON of a backlog file, refusing what a rewrite could not keep."""

from __future__ import annotations

import json
import re
from functools import partial

from tadu.exact_json_float import exact_json_float
from tadu.parse_json import parse_json
from tadu.strict_json_constant import strict_json_constant
from tadu.strict_json_object import strict_json_object

_LOADS = partial(
    json.loads,
    object_pairs_hook=strict_json_object,
    parse_constant=strict_json_constant,
    parse_float=exact_json_float,
)
_SURROGATE_ESCAPE = re.compile(r"\\u[dD][89a-fA-F]")


def parse_file_json(text: str) -> object:
    r"""parse_json, and ValueError for what a rewrite could not keep or JSON does not have.

    Python would drop the first value of a key a merge left twice, it cannot write the half of a
    character an escape such as `\ud800` stands for, and it rounds a number with too many digits.
    It also reads NaN and Infinity, which are not JSON.
    """
    value = parse_json(text, _LOADS)
    if _SURROGATE_ESCAPE.search(text):
        try:
            json.dumps(value, ensure_ascii=False).encode()
        except UnicodeEncodeError as error:
            msg = "an escape is half of a surrogate pair, not a character"
            raise ValueError(msg) from error
    return value
