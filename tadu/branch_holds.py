"""Whether a branch on GitHub is at a commit."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.default_head import default_head
from tadu.proposal_error import ProposalError

if TYPE_CHECKING:
    from tadu.repository_api import RepositoryApi


def branch_holds(api: RepositoryApi, branch: str, commit: str) -> bool:
    """True when GitHub says so; False when it says another commit, or does not say."""
    try:
        return default_head(api, branch)[0] == commit
    except ProposalError:
        return False
