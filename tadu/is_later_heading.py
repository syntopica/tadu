"""Whether a log heading is of a day or month after another day."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

DATED = re.compile(r"\d{4}-\d{2}(?:-\d{2})?")


def is_later_heading(text: str, day: date) -> bool:
    """True when `text` starts with a later month, or a later day where it names one."""
    found = DATED.match(text)
    return found is not None and found[0] > day.isoformat()[: len(found[0])]
