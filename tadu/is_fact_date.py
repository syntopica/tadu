"""Whether a value is a real calendar day written YYYY-MM-DD."""

from __future__ import annotations

import re
from datetime import date


def is_fact_date(value: object) -> bool:
    """True for a 10-character ISO day that exists."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True
