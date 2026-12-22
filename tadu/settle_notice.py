"""The one line `tadu inbox` says about the last settle."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from tadu.settle_status import SettleStatus


def settle_notice(status: SettleStatus | None, now: datetime) -> str | None:
    """A failed or old run comes before its count; None when nobody has to do anything."""
    if status is None:
        return "settle has never run on this machine"
    if status.result == "failed":
        return "the last settle failed"
    # an `at` ahead of now is a clock that was changed, and would never get old
    if not -timedelta(hours=1) <= now - status.at <= timedelta(days=1):
        return "settle last ran more than a day ago"
    one = status.person == 1
    said = "1 source link needs" if one else f"{status.person} source links need"
    return f"{said} a person" if status.person else None
