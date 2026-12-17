"""One fact file as read from disk."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class FactFile:
    """Its path and state folder, the parsed object, or the problem that kept it from parsing.

    `text` is what `data` was parsed from, line endings included.
    """

    path: Path
    folder: str
    data: dict[str, object] | None
    problem: str | None
    text: str = ""
