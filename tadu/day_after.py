"""Move a day along the calendar without falling off its ends."""

from __future__ import annotations

from datetime import date, timedelta


def day_after(day: date, days: int) -> date:
    """`day` plus `days` (minus, when negative); the calendar's first or last day beyond them.

    A window a person asks for, such as `--done-days 999999` for everything, may be longer than
    the calendar.
    """
    try:
        return day + timedelta(days=days)
    except OverflowError:
        return date.max if days > 0 else date.min
