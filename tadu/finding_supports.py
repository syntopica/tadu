"""The state of everything a finding rests on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_support import fact_support
from tadu.rested_on import rested_on
from tadu.seen_digest import seen_digest
from tadu.support import Support

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex


def finding_supports(
    finding: dict[str, object], index: RecordIndex, today: date
) -> tuple[Support, ...]:
    """One per listed fact and check, in file order."""
    stored = finding.get("seen")
    seen = stored if isinstance(stored, dict) else {}
    found = []
    for one in rested_on(finding):
        if one in index.facts.facts:
            found.append(fact_support(index.facts, one, seen.get(one), today))
        elif one not in index.checks:
            found.append(Support(one, "unknown", None, "unknown or unreadable"))
        elif seen.get(one) != seen_digest(index.checks[one][1]):
            found.append(Support(one, "edited", None, "its outcome changed since the last review"))
        else:
            found.append(Support(one, "unchanged", None, "unchanged"))
    return tuple(found)
