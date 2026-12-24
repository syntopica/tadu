"""Keep a text on the line it is printed on."""

from __future__ import annotations

import re

# what str.splitlines ends a line at
LINE_END = re.compile("[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]")


def one_line(text: str) -> str:
    r"""The text with each line end as `\u000a`, so what a file holds cannot start a line."""
    return LINE_END.sub(lambda match: f"\\u{ord(match[0]):04x}", text)
