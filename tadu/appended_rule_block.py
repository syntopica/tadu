"""Put the rule block after what an instruction file holds."""

from __future__ import annotations

from tadu.block_separator import block_separator
from tadu.find_rule_markers import find_rule_markers


def appended_rule_block(text: str, block: str, newline: str) -> str | None:
    """`text`, a blank line and `block`; None when `text` ends inside an open code fence.

    There the block would be part of the code, and its markers would not count.
    """
    after = text + block_separator(text, newline) + block
    return after if any(marker.kind == "open" for marker in find_rule_markers(after)) else None
