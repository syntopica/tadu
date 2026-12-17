"""Compare an assessment with the record as it is now."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_view import AssessmentView
from tadu.last_settlement import last_settlement

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def view_assessment(
    index: RecordIndex, assessment: dict[str, object], fingerprint: str | None
) -> AssessmentView:
    """Whether it is current, and its state.

    `fixed` stops holding when the record says again what was objected to, unless another
    finding corrects it.
    """
    current = assessment["seen"] == fingerprint
    last = last_settlement(assessment)
    back = last == "fixed" and current and not index.corrected.get(str(assessment["of"]))
    if last == "invalid":
        state = "invalid"
    elif assessment["verdict"] not in ("doubt", "disagree"):
        state = "none"
    else:
        state = "open" if last is None or back else "settled"
    return AssessmentView(assessment, current, state)
