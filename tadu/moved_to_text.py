"""Say where a moved task is now."""

from __future__ import annotations

from tadu.check_moved_to import check_moved_to


def moved_to_text(task: dict[str, object]) -> str | None:
    """The id of the task it became, and its repository when recorded; None when it did not move."""
    moved = task.get("moved_to")
    if not isinstance(moved, dict) or check_moved_to(moved):
        return None
    return f"{moved['task']} in {moved.get('repository', 'another repository')}"
