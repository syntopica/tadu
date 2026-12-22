"""What a remote commit says about one task."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RemoteTask:
    """`state` is open, done, cancelled, absent or unreadable; only unreadable has a reason."""

    state: str
    reason: str | None
