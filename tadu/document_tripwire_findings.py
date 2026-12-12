"""D005 for the lines of one document."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.find_citations import find_citations
from tadu.finding import Finding
from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    import re

    from tadu.fact_index import FactIndex


def document_tripwire_findings(
    index: FactIndex,
    path: str,
    text: str,
    tripwires: tuple[tuple[str, str, re.Pattern[str]], ...],
) -> tuple[Finding, ...]:
    """D005 for each line a tripwire matches, unless the line allows that fact."""
    allowed = {
        (line, resolve_fact_id(index, id_text))
        for line, id_text, allow in find_citations(text)
        if allow
    }
    return tuple(
        Finding("D005", "error", path, number, f"matches a tripwire of {fact_id}: {pattern}")
        for number, line in enumerate(text.splitlines(), start=1)
        for fact_id, pattern, compiled in tripwires
        if compiled.search(line) and (number, fact_id) not in allowed
    )
