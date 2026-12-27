"""File one paragraph of a tadu v1 item under the right part."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.fenced_lines import fenced_lines
from tadu.task_id_pattern import TASK_ID_PATTERN

if TYPE_CHECKING:
    from tadu.v1_item_parts import V1ItemParts

ID_TEXT = re.compile(TASK_ID_PATTERN.pattern[1:-2])


def file_v1_paragraph(lines: list[str], parts: V1ItemParts) -> None:
    """`Depends on:` with task ids -> blocked_by, `Done when:` -> done_when, anything else -> notes.

    A `Depends on:` that says more than its ids stays in the notes whole as well; an id in a
    fenced code block under it is part of the code.
    """
    code = fenced_lines(lines)
    text = " ".join(line for line, fenced in zip(lines, code, strict=True) if not fenced)
    if text.startswith("Depends on:") and ID_TEXT.search(text):
        parts.blocked_by += ID_TEXT.findall(text)
        if any(code) or re.sub(r"[\s,;.]|\band\b", "", ID_TEXT.sub("", text[len("Depends on:") :])):
            parts.notes += ([""] if parts.notes else []) + lines
    elif lines[0].startswith("Done when:"):
        first = lines[0][len("Done when:") :].strip()
        parts.done_when += (
            ([""] if parts.done_when else []) + ([first] if first else []) + lines[1:]
        )
    else:
        parts.notes += ([""] if parts.notes else []) + lines
