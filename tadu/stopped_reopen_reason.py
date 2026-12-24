"""Tell a reopen that stopped halfway from a close that did."""

from __future__ import annotations

import re

from tadu.canonical_task_text import canonical_task_text
from tadu.reopened_task import reopened_task
from tadu.task_strings import task_strings

REOPENED = re.compile(r"Reopened (\d{4}-\d{2}-\d{2}): (.+)")


def stopped_reopen_reason(opened: dict[str, object], closed: dict[str, object]) -> str | None:
    """The reason `tadu reopen` was given when it wrote `opened` from `closed`, else None.

    A reopen writes the open file first and deletes the closed one second. None as well when
    the open copy was changed since.
    """
    if "closed" not in closed:
        return None
    for line in reversed(task_strings(opened, "notes")):
        found = REOPENED.fullmatch(line)
        if found:
            day, reason = found.groups()
            same = canonical_task_text(reopened_task(closed, reason, day))
            return reason if canonical_task_text(opened) == same else None
    return None
