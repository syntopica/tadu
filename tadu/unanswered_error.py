"""A request that changes something on GitHub and that GitHub did not answer."""

from __future__ import annotations

from tadu.proposal_error import ProposalError


class UnansweredError(ProposalError):
    """GitHub may have done what was asked, so asking again could do it twice."""

    def __init__(self) -> None:
        super().__init__(
            "GitHub did not answer, so the change may have been made: "
            "look at the repository there before trying again"
        )
