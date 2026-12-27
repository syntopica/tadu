"""Split the value `tadu set` was given for a list field into entries."""

from __future__ import annotations

from tadu.task_field_kinds import TASK_LINE_KEYS

# their entries may hold a comma, so tadu set takes one at a time
LITERAL_KEYS = ("links", "files")


def list_change_parts(key: str, value: str) -> list[str]:
    """The entries: a Markdown line as it is, one link or path, else what commas separate."""
    if key in TASK_LINE_KEYS:
        return [value]
    parts = [value] if key in LITERAL_KEYS else value.split(",")
    return [part.strip() for part in parts if part.strip()]
