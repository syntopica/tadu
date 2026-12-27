"""Compare the two copies a stopped close or move leaves."""

from __future__ import annotations

from tadu.task_field_kinds import TASK_CLOSING_KEYS

# what a close writes or may hold as closed; everything else an open copy must share
CLOSING_KEYS = frozenset({"state", "evidence", *TASK_CLOSING_KEYS})


def changed_since_close(
    opened: dict[str, object],
    record: dict[str, object],
    written: frozenset[str] = CLOSING_KEYS,
) -> list[str]:
    """The keys the open copy and the closed one differ in, beside those the command wrote."""
    return sorted(key for key in {*opened, *record} - written if opened.get(key) != record.get(key))
