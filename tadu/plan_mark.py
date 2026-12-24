"""Work out the new TODO.md for a changed item state without writing anything."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.close_refusal import close_refusal
from tadu.introduced_errors import introduced_errors
from tadu.marked_lines import marked_lines
from tadu.read_log_text import read_log_text
from tadu.read_todo_text import read_todo_text
from tadu.select_item import select_item
from tadu.set_field_lines import set_field_lines
from tadu.split_text_lines import split_text_lines

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.mark_request import MarkRequest


def plan_mark(root: Path, match: str | int, request: MarkRequest) -> tuple[str, str, int] | None:
    """(text read, new text, 1-based item line), or None after reporting a refusal."""
    path = root / "TODO.md"
    before = read_todo_text(path)
    log_text = None if before is None else read_log_text(root / "TODO_LOG.md")
    if before is None or log_text is None:
        return None
    lines, newline = split_text_lines(before)
    first = select_item(lines, match, str(path))
    if first is None:
        return None
    changed = lines
    for name, value in request.fields:
        changed = set_field_lines(changed, first, name, value)
    after = newline.join(marked_lines(changed, first, request.marker, request.note))
    refusal = close_refusal(before, log_text, lines, first) or (
        "would add doctor errors " + ", ".join(added)
        if (added := introduced_errors((before, log_text), (after, log_text)))
        else None
    )
    if refusal is not None:
        print(f"{path}:{first + 1}: {refusal}; refused", file=sys.stderr)
        return None
    return before, after, first + 1
