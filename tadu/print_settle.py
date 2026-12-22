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
    """One object per link with `--json`; else lines, without the silent rows.

    JSON gives the source and the task keys exactly, escaped, so a program can pass them back.
    """
    for source, tasks, row in entries:
        detail = shown_text(row.detail, 1000)
        keys = [f"{task.repository} {task.task}" for task in tasks]
        if as_json:
            value: dict[str, object] = {"source": source, "code": row.code, "person": row.person}
            print(json.dumps(value | {"detail": detail, "tasks": keys}))
        elif row.code not in _SILENT:
            said = f": {detail}" if detail else ""
            print(f"{shown_text(source, 1100)}: {row.code}{said}")
            if row.person:
                for key in keys:
                    print(f"  - {shown_text(key)}")
