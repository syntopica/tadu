"""The text `tadu fmt` would write for a fact file."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_normal_form import fact_normal_form
from tadu.fact_problems import fact_problems
from tadu.parse_strict_json import parse_strict_json

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection

_VERSION = 2


def fact_fmt_text(collection: FactCollection, data: dict[str, object], text: str) -> str | None:
    """The canonical text, or None when the file is already canonical or must be left alone.

    Left alone: a newer or invalid fact, and one whose normal form, so its seal, the
    canonical text would change.
    """
    if data.get("tadu") != _VERSION or fact_problems(data, collection):
        return None
    canonical = canonical_fact_text(data)
    if canonical == text:
        return None
    parsed = parse_strict_json(canonical)
    return (
        canonical
        if isinstance(parsed, dict) and fact_normal_form(parsed) == fact_normal_form(data)
        else None
    )
