"""Parse the JSON of a backlog file, refusing what a rewrite could not keep."""

from __future__ import annotations

import json
import re
from functools import partial

from tadu.parse_json import parse_json
from tadu.strict_json_object import strict_json_object

_LOADS = partial(json.loads, object_pairs_hook=strict_json_object)
_SURROGATE_ESCAPE = re.compile(r"\\u[dD][89a-fA-F]")


def parse_file_json(text: str) -> object:
    r"""parse_json, and ValueError for a key given twice or for half of a surrogate pair.

    Python would drop the first value of a key a merge left twice, and it cannot write the half
    of a character an escape such as `\ud800` stands for.
    """
    value = parse_json(text, _LOADS)
    if _SURROGATE_ESCAPE.search(text):
        try:
            json.dumps(value, ensure_ascii=False).encode()
        except UnicodeEncodeError as error:
            msg = "an escape is half of a surrogate pair, not a character"
            raise ValueError(msg) from error
    return value
