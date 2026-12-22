"""One commit just fetched from a repository's remote."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class RemoteTip:
    """The checkout's top, the branch, its commit, and the folder asked about inside it.

    `place` is empty or ends in `/`.
    """

    root: Path
    branch: str
    commit: str
    place: str
