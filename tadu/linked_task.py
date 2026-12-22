"""One task a source link names."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LinkedTask:
    """The workspace key of its repository, its full id and the mark it must carry."""

    repository: str
    task: str
    mark: str
