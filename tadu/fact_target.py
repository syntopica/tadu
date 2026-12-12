"""Find the fact a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.named_fact_id import named_fact_id
from tadu.read_text_exact import read_text_exact

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_target(collection: FactCollection, text: str) -> tuple[dict[str, object], Path, str]:
    """The fact an id or unique prefix names, its file and the file's text; FactUsageError if none.

    UnreadableFileError when the file cannot be read again.
    """
    index = build_fact_index((collection,))
    found = named_fact_id(index, text)
    fact = index.facts[found][1]
    files = (collection.directory / folder / f"{found}.json" for folder in (FACT_OPEN, FACT_CLOSED))
    path = next(p for p in files if p.exists())
    return fact, path, read_text_exact(path)
