"""How the last settlement of an assessment leaves it."""

from __future__ import annotations


def last_settlement(assessment: dict[str, object]) -> str | None:
    """The `as` of the last entry; None without one or after a `reopened`."""
    entries = assessment.get("settlement")
    if not isinstance(entries, list) or not entries:
        return None
    meaning = str(entries[-1]["as"])
    return None if meaning == "reopened" else meaning
