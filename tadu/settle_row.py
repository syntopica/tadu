"""What `tadu settle` says about one link."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SettleRow:
    """`person`: somebody has to look at it; `detail` may hold untrusted text."""

    code: str
    person: bool
    detail: str
