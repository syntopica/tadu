"""One rule that says whom a fact is about."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import re


@dataclass(frozen=True)
class PersonRule:
    """A pattern searched in `<topic>/<subject>`, and the persons it adds."""

    match: re.Pattern[str]
    persons: tuple[str, ...]
