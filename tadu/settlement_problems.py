"""Check the settlements of an assessment."""

from __future__ import annotations

from tadu.is_fact_date import is_fact_date
from tadu.is_filled_text import is_filled_text
from tadu.is_one_line import is_one_line

_MEANINGS = ("fixed", "stands", "invalid", "reopened")


def settlement_problems(record: dict[str, object]) -> tuple[str, ...]:
    """One problem per entry without a known `as`, a reason, a name and a day."""
    if "settlement" not in record:
        return ()
    entries = record["settlement"]
    if not isinstance(entries, list):
        return ("settlement: must be a list; tadu assessment settle writes it",)
    return tuple(
        f"settlement[{number}]: needs as ({', '.join(_MEANINGS)}), reason, by and on"
        for number, entry in enumerate(entries)
        if not (
            isinstance(entry, dict)
            and entry.get("as") in _MEANINGS
            and all(
                is_filled_text(entry.get(k)) and is_one_line(entry[k]) for k in ("reason", "by")
            )
            and is_fact_date(entry.get("on"))
        )
    )
