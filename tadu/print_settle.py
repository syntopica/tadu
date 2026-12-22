"""Print what `tadu settle` found."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.shown_text import shown_text

if TYPE_CHECKING:
    from tadu.linked_task import LinkedTask
    from tadu.settle_row import SettleRow

# nothing to tell a person; `--json` has them
_SILENT = ("settled", "waiting")


def print_settle(
    entries: list[tuple[str, tuple[LinkedTask, ...], SettleRow]], *, as_json: bool
) -> None:
    """One object per link with `--json`; else lines, without the silent rows."""
    for source, tasks, row in entries:
        shown: dict[str, object] = {
            "source": shown_text(source, 1100),
            "code": row.code,
            "person": row.person,
            "detail": shown_text(row.detail, 1000),
            "tasks": [shown_text(f"{task.repository} {task.task}") for task in tasks],
        }
        if as_json:
            print(json.dumps(shown))
        elif row.code not in _SILENT:
            said = f": {shown['detail']}" if shown["detail"] else ""
            print(f"{shown['source']}: {row.code}{said}")
            if row.person:
                for task in tasks:
                    print(f"  - {shown_text(f'{task.repository} {task.task}')}")
