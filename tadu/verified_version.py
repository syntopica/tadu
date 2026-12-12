"""One verified fact as a commit recorded it."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VerifiedVersion:
    """The fact's id, the commit that recorded it, and its normal form there."""

    fact_id: str
    commit: str
    normal_form: bytes
