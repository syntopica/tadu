"""The group of a record in the list of what needs another look."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_agreed import is_agreed
from tadu.is_real_look import is_real_look

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView

_GONE = ("superseded", "refuted", "dropped")
_REPLACED = ("corrected", "pending")


def assessment_group(status: str, views: tuple[AssessmentView, ...]) -> str | None:
    """The first of ASSESSMENT_GROUPS that fits; None when the record is not in the list."""
    objections = [v for v in views if v.state == "open"]
    if status in _GONE or (status in _REPLACED and not objections):
        return None
    now = {v.data["verdict"] for v in objections if v.current}
    looks = [v for v in views if is_real_look(v)]
    if status not in _REPLACED and now:
        return "disagree" if "disagree" in now else "doubt"
    if objections or (looks and not any(v.current for v in looks)):
        return "recheck"
    return "agreed" if is_agreed(status, views) else "open"
