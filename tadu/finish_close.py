"""Finish, in memory, a close that logged its entry and stopped before removing the item."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.entry_text import entry_text
from tadu.fenced_lines import fenced_lines
from tadu.item_category import item_category
from tadu.item_span_end import item_span_end
from tadu.log_entry_conflict import log_entry_conflict
from tadu.markdown_headings import markdown_headings
from tadu.remove_lines import remove_lines
from tadu.render_log_entry import render_log_entry
from tadu.with_gained_lines import with_gained_lines

if TYPE_CHECKING:
    from tadu.backlog_item import BacklogItem
    from tadu.closing import Closing

PROOF_PREFIXES = ("  - Evidence: ", "  - Resolution: ")
AGAIN = "  - Close run again: "
TAIL_PREFIXES = (*PROOF_PREFIXES, AGAIN)


def finish_close(
    lines: tuple[list[str], list[str]], first: int, entry: BacklogItem, closing: Closing
) -> tuple[list[str], list[str]] | str:
    """The backlog without the item and the log with `entry` completed, or why it cannot be.

    `lines` are those of TODO.md and TODO_LOG.md; the item starts at index `first`.

    The entry already written is the record: its date, title and category stay, and nothing
    is logged twice. What the close run again would add and the entry lacks is kept: new
    evidence goes after the entry's last line, and a result the entry has none of goes
    before its proof line, and text the item gained since goes where the item has it (see
    with_gained_lines). A different state, result or
    resolution is refused, so nothing recorded is replaced. A close run on another day than
    the entry's adds that day (`Close run again:`), as the entry keeps its own: the day a
    stopped close was finished, or an item reopened under its old ID was closed again.
    """
    todo, log = lines
    end = item_span_end(todo, first)
    section = item_category(markdown_headings(todo, fenced_lines(todo)), first, 2)
    head, *wanted = render_log_entry(todo[first:end], closing, section)
    if entry_text(head) != entry_text(log[entry.line - 1]):
        return (
            f"has the ID of another closed item, {entry_text(log[entry.line - 1])!r} at "
            f"TODO_LOG.md:{entry.line}; remove the `ID:` line of the open item if they are two "
            "pieces of work, or give that text with --title if they are one"
        )
    recorded = log[entry.line : entry.end_line]
    conflict = log_entry_conflict(entry, recorded, wanted, closing.state)
    if conflict is not None:
        return conflict
    added = len(wanted) - (1 + bool(closing.result))  # what follows is this close's own
    whole = with_gained_lines(recorded, wanted[:added])
    missing = [line for line in wanted[added:] if line not in whole]
    if entry.day is not None and entry.day != closing.day:
        missing += [day] if (day := f"{AGAIN}{closing.day.isoformat()}") not in whole else []
    proofs = [line for line in missing if line.startswith(TAIL_PREFIXES)]
    results = [line for line in missing if not line.startswith(TAIL_PREFIXES)]
    offsets = [index for index, line in enumerate(whole) if line.startswith(PROOF_PREFIXES)]
    at = offsets[0] if offsets else len(whole)
    finished = [*whole[:at], *results, *whole[at:], *proofs]
    kept = remove_lines(todo, first, end)
    return kept, [*log[: entry.line], *finished, *log[entry.end_line :]]
