"""What GitHub answered to a step of a proposal that changes something."""

from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

from tadu.proposal_reply import proposal_reply
from tadu.unanswered_error import UnansweredError

if TYPE_CHECKING:
    from tadu.github_reply import GithubReply


def sent_reply(reply: GithubReply) -> dict[str, object]:
    """The JSON object of a successful answer, as proposal_reply gives it and raises.

    No answer, or a server error, does not say whether GitHub made the change: UnansweredError.
    """
    if reply.status == 0 or reply.status >= HTTPStatus.INTERNAL_SERVER_ERROR:
        raise UnansweredError
    return proposal_reply(reply)
