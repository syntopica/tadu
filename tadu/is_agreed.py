"""Whether a record is clear."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_real_look import is_real_look
from tadu.model_maker import model_maker

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView

_ENOUGH = 80
_MAKERS = 2


def is_agreed(status: str, views: tuple[AssessmentView, ...]) -> bool:
    """Models of two makers looked at the evidence of the present text and agreed, with 80 or more.

    A stale fact needs a newer reading and a finding in review its review, whatever they say.
    """
    agreeing = {
        model_maker(v.data)
        for v in views
        if v.current
        and is_real_look(v)
        and v.data["verdict"] == "agree"
        and int(str(v.data["confidence"])) >= _ENOUGH
    }
    return status not in ("stale", "review") and len(agreeing) >= _MAKERS
