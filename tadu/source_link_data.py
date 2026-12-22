"""Decode the text of a link file."""

from __future__ import annotations

import json

from tadu.parse_strict_json import parse_strict_json
from tadu.shown_text import shown_text
from tadu.source_link_error import SourceLinkError

_KEYS = {"version", "source", "revision", "tasks"}


def source_link_data(text: str) -> dict[str, object]:
    """The object of a version 1 link with exactly its keys; its values are not checked yet."""
    try:
        data = parse_strict_json(text)
        json.dumps(data, ensure_ascii=False).encode()  # a lone surrogate cannot be written back
    except RecursionError as error:
        msg = "nested too deep"
        raise SourceLinkError(msg) from error
    except ValueError as error:
        msg = shown_text(f"not strict JSON in UTF-8: {error}")
        raise SourceLinkError(msg) from error
    # an unknown key would be lost when the file is written again
    if not isinstance(data, dict) or set(data) - {"released"} != _KEYS:
        msg = f"the keys must be {', '.join(sorted(_KEYS))} and at most released"
        raise SourceLinkError(msg)
    if type(data["version"]) is not int or data["version"] != 1:
        msg = "version is not 1"
        raise SourceLinkError(msg)
    return data
