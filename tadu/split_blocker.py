"""Take a v1 blocked item's blocker out of its notes."""

from __future__ import annotations

from tadu.fenced_lines import fenced_lines


def split_blocker(notes: list[str]) -> tuple[str, str, list[str]]:
    """(blocker, unblock action, remaining notes) from the first paragraph of the notes.

    The paragraph becomes one line; text after "Smallest unblock:" is the unblock action. A
    fenced code block is no part of it and stays in the notes as written.
    """
    text = [
        bool(line) and not fenced for line, fenced in zip(notes, fenced_lines(notes), strict=True)
    ]
    if True not in text:
        return "", "", notes
    start = text.index(True)
    cut = text.index(False, start) if False in text[start:] else len(notes)
    first = " ".join(line.strip() for line in notes[start:cut])
    blocker, _, unblock = first.partition("Smallest unblock:")
    action = unblock.strip().rstrip(".")
    action = f"{action[:1].upper()}{action[1:]}." if action else ""
    after = notes[cut + 1 :] if notes[cut : cut + 1] == [""] else notes[cut:]
    before = notes[:start] if after else notes[: max(start - 1, 0)]
    return blocker.strip() or first, action, [*before, *after]
