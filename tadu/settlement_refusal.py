"""Why an assessment cannot be settled that way."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.last_settlement import last_settlement

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView


def settlement_refusal(view: AssessmentView, meaning: str, *, corrected: bool) -> str | None:
    """The reason, or None when `meaning` may be added to the assessment as it stands.

    `corrected` says that another finding corrects the one it judges.
    """
    last, verdict = last_settlement(view.data), view.data["verdict"]
    if meaning == "reopened":
        return None if last else "as: it is not settled, so there is nothing to reopen"
    if last:
        return f"as: already settled as {last}; add --as reopened first if that was wrong"
    if meaning != "invalid" and verdict not in ("doubt", "disagree"):
        return f"as: {verdict} is not an objection; only invalid sets it aside"
    unchanged = meaning == "fixed" and view.current and not corrected
    wrong = "as: the record still says what was objected to: correct it first"
    return f"{wrong}, or settle as stands if it was right" if unchanged else None
