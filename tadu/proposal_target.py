"""The repository a proposal changes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.repository_entry import RepositoryEntry


@dataclass(frozen=True)
class ProposalTarget:
    """The workspace's entry, the GitHub `owner/name` and the backlog's directory in the checkout."""

    entry: RepositoryEntry
    name: str
    source: Path
