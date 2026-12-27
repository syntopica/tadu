"""Re-run the source checks of a fact being verified and record them."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_source import check_source
from tadu.fact_write_error import FactWriteError
from tadu.is_filled_text import is_filled_text
from tadu.refused_source_codes import REFUSED_SOURCE_CODES

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def verify_fact_sources(collection: FactCollection, fact: dict[str, object]) -> list[object]:
    """The fact's sources, each hashed document or ruling with its `checks`.

    FactWriteError without sources, or on a hash that differs, evidence missing or outside
    its root, or a quote not found. A quote that cannot be checked (V010) is recorded as such.
    """
    sources = fact.get("sources")
    if not isinstance(sources, list) or not sources:
        msg = "sources: needs at least one source"
        raise FactWriteError((msg,))
    out: list[object] = []
    problems: list[str] = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            out.append(source)
            continue
        found = check_source(collection, source)
        if found.problem_code in REFUSED_SOURCE_CODES:
            problems.append(f"sources[{index}]: {found.problem_code} {found.message}")
        hashed = source.get("kind") == "document" or (
            source.get("kind") == "ruling" and is_filled_text(source.get("sha256"))
        )
        if not hashed or found.hash is None:
            out.append(source)
            continue
        checks = {"hash": "ok", "quote": found.quote}
        if found.quote == "unchecked":
            checks["reason"] = found.reason
        out.append({**source, "checks": checks})
    if problems:
        raise FactWriteError(tuple(problems))
    return out
