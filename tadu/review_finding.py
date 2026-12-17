"""Bring a finding up to date with what it rests on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_write_error import FactWriteError

if TYPE_CHECKING:
    from tadu.support import Support

_STANDING = ("unchanged", "edited", "stale")


def review_finding(finding: dict[str, object], supports: tuple[Support, ...]) -> dict[str, object]:
    """The finding with each superseded fact's current successor in its place.

    FactWriteError when something under it has no successor that could stand in: the conclusion
    then has to be edited or corrected by a person or agent.
    """
    fallen = tuple(
        f"{s.id}: {s.message}; change the finding or correct it"
        for s in supports
        if s.state not in _STANDING and (s.state != "superseded" or s.successor is None)
    )
    if fallen:
        raise FactWriteError(fallen)
    # keys: a finding lists each id once
    now = {s.id: s.successor or s.id for s in supports}
    facts = finding.get("facts")
    if not isinstance(facts, list):
        return finding
    # keys: a successor the finding already lists is not listed twice
    return {**finding, "facts": list(dict.fromkeys(now[str(i)] for i in facts))}
