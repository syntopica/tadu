"""The text that says whether two log entries are about the same item."""

from __future__ import annotations

from tadu.category_prefix_pattern import CATEGORY_PREFIX_PATTERN
from tadu.item_state_pattern import ITEM_STATE_PATTERN


def entry_text(line: str) -> str:
    """The first line of an entry without its box, day, bold category and closing full stop."""
    found = ITEM_STATE_PATTERN.match(line)
    text = found.group(3) if found else line
    return CATEGORY_PREFIX_PATTERN.sub("", text, count=1).strip().rstrip(".")
