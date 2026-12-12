"""A claimed fact left open too long: V014."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.finding import Finding

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def claimed_stale_findings(
    path: Path, data: dict[str, object], collection: FactCollection, today: date
) -> tuple[Finding, ...]:
    """V014 when a claimed fact is older than `claimed_stale_after_days`, counted from `created`."""
    if data.get("state") != "claimed":
        return ()
    days = (today - date.fromisoformat(str(data["created"]))).days
    if days <= collection.claimed_stale_after_days:
        return ()
    message = f"claimed for {days} days (limit {collection.claimed_stale_after_days}): verify, refute or drop it"
    return (Finding("V014", "warning", str(path), 0, message),)
