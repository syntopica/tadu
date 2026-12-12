"""D005 for the lines of one document."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding

_MAX_LINE = 2000

if TYPE_CHECKING:
    import re


def document_tripwire_findings(
    path: str,
    text: str,
    allowed: frozenset[tuple[int, str | tuple[str, ...]]],
    tripwires: tuple[tuple[str, str, re.Pattern[str]], ...],
) -> tuple[Finding, ...]:
    """D005 for each line a tripwire matches, unless the line allows that fact.

    Only the first 2000 characters of a line are matched, which bounds the time a pattern takes.
    """
    return tuple(
        Finding("D005", "error", path, number, f"matches a tripwire of {fact_id}: {pattern}")
        for number, line in enumerate(text.splitlines(), start=1)
        for fact_id, pattern, compiled in tripwires
        if compiled.search(line[:_MAX_LINE]) and (number, fact_id) not in allowed
    )
