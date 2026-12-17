"""Refuse evidence that a check names and cannot be found."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_entry_problems import evidence_entry_problems
from tadu.fact_write_error import FactWriteError

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def checked_evidence(
    collection: FactCollection, check: dict[str, object], known: object
) -> dict[str, object]:
    """The check unchanged; FactWriteError when an entry not in `known` is missing or escapes.

    An entry that was there already may live on another machine, so doctor only warns about it.
    """
    entries, old = check.get("evidence"), known if isinstance(known, list) else []
    new = [e for e in entries if e not in old] if isinstance(entries, list) else []
    problems = evidence_entry_problems(collection, {"evidence": new})
    if problems:
        raise FactWriteError(tuple(message for _, message in problems))
    return check
