"""Find the closed copy of a fact whose move from open/ was interrupted."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.claimed_fact_form import claimed_fact_form
from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.fact_write_error import FactWriteError
from tadu.parse_strict_json import parse_strict_json
from tadu.strict_json_error import StrictJsonError

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def finished_fact_close(
    collection: FactCollection, fact_id: str, state: str
) -> tuple[dict[str, object], Path] | None:
    """The closed fact in `state` and the open file still left beside it, else None.

    FactWriteError when the open file is not the claimed form of the closed one (it was edited).
    """
    left = collection.directory / FACT_OPEN / f"{fact_id}.json"
    done = collection.directory / FACT_CLOSED / f"{fact_id}.json"
    if not (left.exists() and done.exists()):
        return None
    try:
        closed = parse_strict_json(done.read_text(encoding="utf-8"))
        opened = parse_strict_json(left.read_text(encoding="utf-8"))
    except (OSError, ValueError, StrictJsonError):
        return None
    if not (isinstance(closed, dict) and closed.get("state") == state and isinstance(opened, dict)):
        return None
    if claimed_fact_form(opened) != claimed_fact_form(closed):
        msg = f"{left} differs from {done}: it was edited after the close began, so nothing was changed"
        raise FactWriteError((msg,))
    return closed, left
