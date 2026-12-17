"""A fact, finding or check with the opinions about it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView
    from tadu.fact_collection import FactCollection


@dataclass(frozen=True)
class AssessedRecord:
    """The record, its kind and status, every opinion of it, and its group in the list.

    `group` is None for a record that is not in the list.
    """

    id: str
    collection: FactCollection
    data: dict[str, object]
    status: str
    views: tuple[AssessmentView, ...]
    group: str | None
