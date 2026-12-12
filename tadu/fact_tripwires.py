"""The tripwires of a collection's current verified facts."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.fact_status import fact_status
from tadu.has_nested_quantifier import has_nested_quantifier

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex


def fact_tripwires(
    index: FactIndex, collection: FactCollection, today: date
) -> tuple[tuple[str, str, re.Pattern[str]], ...]:
    """`(fact id, pattern text, compiled)` per tripwire of a current or stale fact of `collection`.

    Superseded, retracted and claimed facts do not fire. An invalid or hang-prone pattern is skipped (V021).
    """
    found = []
    for fact_id, (owner, data) in sorted(index.facts.items()):
        if owner.manifest != collection.manifest:
            continue
        if fact_status(index, fact_id, today) not in ("current", "stale"):
            continue
        patterns = data.get("tripwires")
        for text in patterns if isinstance(patterns, list) else ():
            try:
                if not has_nested_quantifier(str(text)):
                    found.append((fact_id, str(text), re.compile(str(text), re.IGNORECASE)))
            except (re.error, OverflowError):
                continue
    return tuple(found)
