"""The state of one fact or check under a finding."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Support:
    """Its id, what happened to it, the fact that replaces it, and a sentence for a person."""

    id: str
    state: str
    successor: str | None
    message: str
