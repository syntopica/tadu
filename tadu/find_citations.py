"""Find the fact citations and allow markers in a text."""

from __future__ import annotations

import re

_MARKER = re.compile(r"\[\[fact:([^\]\s]*)\]\]|<!--\s*tadu:allow\s+(\S+?)\s*-->")


def find_citations(text: str) -> tuple[tuple[int, str, bool], ...]:
    """`(line, id_text, allow)` per `[[fact:<id>]]` (allow False) and `<!-- tadu:allow <id> -->` (True).

    Lines count from 1; a marker is found in the order it appears. Pure text: a frozen file is
    the scanner's business.
    """
    return tuple(
        (number, found.group(1) or found.group(2) or "", found.group(1) is None)
        for number, line in enumerate(text.splitlines(), start=1)
        for found in _MARKER.finditer(line)
    )
