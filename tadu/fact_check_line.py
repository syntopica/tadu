"""One line of `fact check`."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.source_check import SourceCheck


def fact_check_line(index: int, source: dict[str, object], found: SourceCheck) -> str:
    """Index, kind, hash result, quote result, reason and problem code of one source."""
    if found.hash is None:
        result = "-"
    else:
        result = "ok" if found.hash == source.get("sha256") else "differs"
    code = found.problem_code or "-"
    return (
        f"{index} {source.get('kind')} hash={result} quote={found.quote} "
        f"reason={found.reason!r} code={code}"
    )
