"""The facts a document allows line by line."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def allowed_citations(
    index: FactIndex, citations: tuple[tuple[int, str, bool], ...]
) -> frozenset[tuple[int, str | tuple[str, ...]]]:
    """`(line, fact id)` of each `<!-- tadu:allow ID -->` marker; an unknown id stays as candidates."""
    return frozenset(
        (line, resolve_fact_id(index, id_text)) for line, id_text, allow in citations if allow
    )
