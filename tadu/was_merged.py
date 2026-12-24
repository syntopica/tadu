"""Whether GitHub merged a pull request."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.proposal_error import ProposalError

if TYPE_CHECKING:
    from tadu.repository_api import RepositoryApi


def was_merged(api: RepositoryApi, number: object) -> bool:
    """True when GitHub says so; False when it says it is not merged, or does not say."""
    try:
        return api.get(f"/pulls/{number}").get("merged") is True
    except ProposalError:
        return False
