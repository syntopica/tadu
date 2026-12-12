"""A verified fact past its review date: V013."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_status import fact_status
from tadu.finding import Finding

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_file import FactFile
    from tadu.fact_index import FactIndex


def fact_stale_findings(
    sound: tuple[tuple[FactFile, dict[str, object]], ...], index: FactIndex, today: date
) -> tuple[Finding, ...]:
    """V013 for each stale fact: current, not a retraction, and past its review date."""
    return tuple(
        Finding(
            "V013", "warning", str(file.path), 0, f"stale: as of {data.get('as_of')}; review it"
        )
        for file, data in sound
        if data.get("state") == "verified"
        and fact_status(index, str(data.get("id")), today) == "stale"
    )
