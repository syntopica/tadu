"""Find the fact a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.fact_usage_error import FactUsageError
from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_target(collection: FactCollection, text: str) -> tuple[dict[str, object], Path]:
    """The fact an id or unique prefix names, and the file it is in; FactUsageError otherwise."""
    index = build_fact_index((collection,))
    found = resolve_fact_id(index, text)
    if not isinstance(found, str):
        msg = f"ambiguous fact id {text}: {', '.join(found)}" if found else f"no fact {text}"
        raise FactUsageError(msg)
    fact = index.facts[found][1]
    files = (collection.directory / folder / f"{found}.json" for folder in (FACT_OPEN, FACT_CLOSED))
    return fact, next(p for p in files if p.exists())
