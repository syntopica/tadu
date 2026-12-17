"""One line about an opinion."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.assessment_view import AssessmentView


def assessment_line(view: AssessmentView) -> str:
    """The model, its verdict and percentage, what it did, the day and, of an objection, why."""
    said = view.data
    words = [str(said["model"]), str(said["verdict"])]
    words += [f"{said['confidence']}%"] if "confidence" in said else []
    did, reason = said.get("did"), said["reason"]
    words += [",".join(map(str, did))] if isinstance(did, list) else []
    words.append(str(said["assessed"]))
    words += [] if said["independent"] else ["(not independent)"]
    words += [] if view.current else ["(outdated)"]
    words += [f"({view.state})"] if view.state in ("settled", "invalid") else []
    line = " ".join(words)
    return f"{line}: {reason[0]}" if view.state == "open" and isinstance(reason, list) else line
