"""What the links of adopted sources say after a move."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.source_link import SourceLink


@dataclass(frozen=True)
class LinkMove:
    """The links to change in a workspace: tasks go from one repository key to another.

    `new_ids` holds the id each task has in the repository `to`.
    """

    workspace: Path
    links: tuple[SourceLink, ...]
    repository: str
    to: str
    new_ids: dict[str, str]
