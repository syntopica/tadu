"""D001 to D004 for the citations of one document."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_status import fact_status
from tadu.finding import Finding
from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_index import FactIndex

_CLOSED = ("claimed", "refuted", "dropped")


def document_citation_findings(
    index: FactIndex, path: str, citations: tuple[tuple[int, str, bool], ...], today: date
) -> tuple[Finding, ...]:
    """D001 for an id or allow marker that is unknown or ambiguous; D002 to D004 for a citation.

    D002 is a claimed, refuted or dropped fact, D003 a superseded one (its successor named), D004 a
    stale one. An allow marker that resolves, and a retracted fact, are clean.
    """
    found = []
    for line, id_text, allow in citations:
        resolved = resolve_fact_id(index, id_text)
        if not isinstance(resolved, str):
            seen = ", ".join(resolved) if resolved else "none"
            kind = "ambiguous" if resolved else "unknown"
            found.append(Finding("D001", "error", path, line, f"{kind} fact id {id_text}: {seen}"))
            continue
        status = fact_status(index, resolved, today)
        if allow:
            continue
        if status in _CLOSED:
            found.append(Finding("D002", "warning", path, line, f"cites {status} fact {resolved}"))
        elif status == "superseded":
            successor = ", ".join(index.successors[resolved])
            message = f"cites superseded fact {resolved}; cite {successor}"
            found.append(Finding("D003", "error", path, line, message))
        elif status == "stale":
            found.append(Finding("D004", "warning", path, line, f"cites stale fact {resolved}"))
    return tuple(found)
