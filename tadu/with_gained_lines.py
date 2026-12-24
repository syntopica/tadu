"""Add to a log entry the text its item gained since."""

from __future__ import annotations

from difflib import SequenceMatcher

LABELS = ("  - Result: ", "  - Evidence: ", "  - Resolution: ", "  - Close run again: ")


def with_gained_lines(recorded: list[str], item: list[str]) -> list[str]:
    """The entry's lines, all of them, with the item's other lines where the item has them.

    A block the item gained goes in whole, its blank lines and fences included. A line the item
    changed follows the recorded one, and nothing goes after the lines closing added.
    """
    left = iter(recorded)
    if all(line in left for line in item):  # a plain diff may miss that nothing was gained
        return recorded
    merged: list[str] = []
    for _, start, stop, first, last in SequenceMatcher(
        None, recorded, item, autojunk=False
    ).get_opcodes():
        held = recorded[start:stop]
        if held == item[first:last]:
            merged += held
            continue
        closing = next((n for n, line in enumerate(held) if line.startswith(LABELS)), len(held))
        merged += [*held[:closing], *item[first:last], *held[closing:]]
    return merged
