"""A program that answers for one other system, as the user's config names it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class Provider:
    """`command` starts with an absolute path; `auto` lists the workspaces that may complete."""

    name: str
    command: tuple[str, ...]
    auto: tuple[Path, ...]
