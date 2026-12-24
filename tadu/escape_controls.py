"""Write control characters as visible text."""

from __future__ import annotations

import re

# Everything in Unicode's category Cc except tab, newline and the return of a CRLF line ending.
CONTROL = re.compile(r"\r(?!\n)|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")


def escape_controls(text: str) -> str:
    r"""The text with each control character as `\u001b`, which JSON output reads back as it was."""
    return CONTROL.sub(lambda match: f"\\u{ord(match[0]):04x}", text)
