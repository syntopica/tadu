"""Record what each fact and check under a finding says now."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_write_error import FactWriteError
from tadu.rested_on import rested_on
from tadu.seen_digest import seen_digest

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def stamp_seen(
    finding: dict[str, object], index: RecordIndex, kept: dict[str, str]
) -> dict[str, object]:
    """The finding with one digest per listed id: the one in `kept`, else today's.

    FactWriteError for an id that no collection of the checkout holds.
    """
    known = {**index.facts.facts, **index.checks}
    ids = rested_on(finding)
    unknown = tuple(f"{i}: no such fact or check in this checkout" for i in ids if i not in known)
    if unknown:
        raise FactWriteError(unknown)
    # keys: an id listed twice is refused when the finding is saved
    return {**finding, "seen": {i: kept.get(i) or seen_digest(known[i][1]) for i in ids}}
