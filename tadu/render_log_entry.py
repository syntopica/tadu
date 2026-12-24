"""Turn a backlog item into a dated closed-work entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.category_prefix_pattern import CATEGORY_PREFIX_PATTERN
from tadu.fenced_lines import fenced_lines
from tadu.item_date_prefix_pattern import ITEM_DATE_PREFIX_PATTERN
from tadu.open_item_pattern import OPEN_ITEM_PATTERN
from tadu.required_log_labels import REQUIRED_LOG_LABELS
from tadu.title_end import title_end

if TYPE_CHECKING:
    from tadu.closing import Closing


def render_log_entry(item: list[str], closing: Closing, section: str | None) -> list[str]:
    """The entry lines: the item's text and continuation kept, then Result and the proof line.

    `closing.title` takes the place of the whole title, wrapped lines included, and leaves the
    item its category.
    """
    own = OPEN_ITEM_PATTERN.sub("", item[0], count=1).strip()
    own, text = (
        ITEM_DATE_PREFIX_PATTERN.sub("", line, count=1) for line in (own, closing.title or own)
    )
    prefix = CATEGORY_PREFIX_PATTERN.match(text)
    if closing.category or prefix is None:
        held = None if closing.category else CATEGORY_PREFIX_PATTERN.match(own)
        label = held[0] if held else f"**{closing.category or section or 'General'}:** "
        text = label + (text[prefix.end() :] if prefix else text)
    kept = title_end(item, fenced_lines(item), 0) if closing.title else 1
    lines = [f"- [{closing.state}] {closing.day.isoformat()} — {text}", *item[kept:]]
    if closing.result:
        lines.append(f"  - Result: {closing.result}")
    lines.append(f"  - {REQUIRED_LOG_LABELS[closing.state][1]} {closing.proof}")
    return lines
