"""The exit status of `tadu settle`."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.settle_row import SettleRow


def settle_exit(rows: list[SettleRow], *, failed: bool) -> int:
    """2 when the run could not finish, 1 when something needs a person, else 0."""
    if failed:
        return 2
    return 1 if any(row.person for row in rows) else 0
