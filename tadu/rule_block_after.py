"""An instruction file's text once it holds the current rule block."""

from __future__ import annotations

from tadu.appended_rule_block import appended_rule_block
from tadu.convert_newlines import convert_newlines
from tadu.dominant_newline import dominant_newline
from tadu.replace_rule_block import replace_rule_block


def rule_block_after(before: str, text: str, opening: str, *, adopt_legacy: bool) -> str | None:
    """`before` with its block replaced, or the block appended; None when neither can be done.

    `opening` starts a file that has no text yet. The file's own newlines are kept.
    """
    newline = dominant_newline(before)
    block = convert_newlines(text, newline)
    after = replace_rule_block(before, block, adopt_legacy=adopt_legacy)
    if after is not None:
        return after
    return appended_rule_block(before or convert_newlines(opening, newline), block, newline)
