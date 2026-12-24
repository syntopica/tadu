"""Every day a task was closed on."""

from __future__ import annotations

import re

from tadu.task_str import task_str
from tadu.task_strings import task_strings

DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
# the line reopen_note writes for the day a reopened task loses
WAS_CLOSED = re.compile(rf"- Was \S+, closed ({DAY.pattern})\.")


def closed_days(task: dict[str, object]) -> tuple[str, ...]:
    """Its `closed` day, then the ones `tadu reopen` moved to its notes, as `YYYY-MM-DD`."""
    now = task_str(task, "closed") or ""
    found = [WAS_CLOSED.fullmatch(line) for line in task_strings(task, "notes")]
    return (*([now] if DAY.fullmatch(now) else []), *(match[1] for match in found if match))
