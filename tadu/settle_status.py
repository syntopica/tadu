"""How the last written `tadu settle` of a workspace ended on this machine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


@dataclass(frozen=True)
class SettleStatus:
    """`result` is `ran` or `failed`; `links` and `person` are counts, never IDs or text."""

    at: datetime
    result: str
    links: int
    person: int
