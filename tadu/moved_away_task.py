"""Build the closed record a moved task leaves."""

from __future__ import annotations


def moved_away_task(
    task: dict[str, object], new_id: str, label: str | None, day: str
) -> dict[str, object]:
    """The task as cancelled, with the id it has now and the repository only when one was named."""
    return {
        **task,
        "state": "cancelled",
        "closed": day,
        "resolution": f"Moved to {label or 'another repository'}.",
        "moved_to": {"task": new_id, **({} if label is None else {"repository": label})},
    }
