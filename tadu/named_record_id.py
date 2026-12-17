"""The full id of the finding or check a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_usage_error import FactUsageError

if TYPE_CHECKING:
    from collections.abc import Iterable

    from tadu.record_kind import RecordKind

_SHORTEST = 10  # the kind's prefix and 8 hex digits


def named_record_id(ids: Iterable[str], kind: RecordKind, text: str) -> str:
    """The one id that `text`, an id or a prefix of 10 characters or more, begins."""
    found = sorted(i for i in ids if i.startswith(text)) if len(text) >= _SHORTEST else []
    if len(found) == 1:
        return found[0]
    msg = (
        f"ambiguous {kind.name} id {text}: {', '.join(found)}"
        if found
        else f"no {kind.name} {text} (give {kind.prefix} and at least 8 hex digits)"
    )
    raise FactUsageError(msg)
