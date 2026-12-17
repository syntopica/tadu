"""An assessment beside the record as it is now."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AssessmentView:
    """The stored object, whether the record still says what it judged, and what became of it.

    `state` is `invalid` (counts for nothing), `settled`, `open` (an objection nobody settled)
    or `none` (not an objection).
    """

    data: dict[str, object]
    current: bool
    state: str
