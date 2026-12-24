"""Write what an output's encoding cannot hold as visible text."""

from __future__ import annotations

import json


def escape_unencodable(text: str, encoding: str | None) -> str:
    r"""The text with each character `encoding` lacks as `\u65e5`, which JSON reads back as it was.

    A character past U+FFFF becomes a pair of them, as JSON writes it. None is an output held
    in memory, which takes any text.
    """
    shown: dict[int, str] = {}
    for char in set(text) if encoding and not text.isascii() else ():
        try:
            char.encode(encoding or "")
        except UnicodeEncodeError:
            # keys: one per character; json.dumps puts it between quotes, which are cut off
            shown[ord(char)] = json.dumps(char)[1:-1]
    return text.translate(shown) if shown else text
