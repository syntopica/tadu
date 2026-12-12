"""The full id of the fact a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_usage_error import FactUsageError
from tadu.resolve_fact_id import resolve_fact_id

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex


def named_fact_id(index: FactIndex, text: str) -> str:
    """The id `text` (an id or unique prefix) names; FactUsageError for none or several."""
    found = resolve_fact_id(index, text)
    if isinstance(found, str):
        return found
    if found:
        msg = f"ambiguous fact id {text}: {', '.join(found)}"
    elif text.startswith("f-") and len(text) < 10:  # noqa: PLR2004 - f- and 8 hex digits
        msg = "fact id prefix too short (need f- and 8 hex digits)"
    else:
        msg = f"no fact {text}"
    raise FactUsageError(msg)
