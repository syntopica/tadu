"""What a reopened task's notes say about its close."""

from __future__ import annotations

from tadu.task_str import task_str
from tadu.task_strings import task_strings

CLOSING_TEXTS = (
    ("result", "Result"),
    ("resolution", "Resolution"),
    ("duplicate_of", "Duplicate of"),
    ("superseded_by", "Superseded by"),
)


def reopen_note(closed: dict[str, object], reason: str, day: str) -> list[str]:
    """Markdown lines: when and why it was reopened, then every closing key it loses."""
    was, since = closed.get("state", "closed"), closed.get("closed", "on a day it did not record")
    lines = [f"Reopened {day}: {reason}", f"- Was {was}, closed {since}."]
    lines += [f"- {name}: {task_str(closed, key)}" for key, name in CLOSING_TEXTS if key in closed]
    first, *more = task_strings(closed, "evidence") or ("",)
    if first or more:
        lines += [f"- Evidence: {first}".rstrip(), *(f"  {line}" if line else "" for line in more)]
    return lines
