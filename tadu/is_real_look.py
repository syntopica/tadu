"""Whether an assessment is a look at the evidence by an independent model."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView


def is_real_look(view: AssessmentView) -> bool:
    """Independent, did more than read the text, could judge and was not set aside, at any time."""
    said = view.data
    return (
        said["independent"] is True
        and said["verdict"] != "unable"
        and said["did"] != ["text"]
        and view.state != "invalid"
    )
