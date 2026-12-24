"""Write a JSON message that any reader of UTF-8 gets whole."""

from __future__ import annotations

import json


def json_line(message: object) -> str:
    """One line of JSON; half of a surrogate pair, which UTF-8 cannot hold, keeps it all in ASCII."""
    text = json.dumps(message, ensure_ascii=False)
    try:
        text.encode()
    except UnicodeEncodeError:
        text = json.dumps(message)
    return f"{text}\n"
