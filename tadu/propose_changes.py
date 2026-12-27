"""Propose a change to GitHub as the person who asked."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.confirmed_repository import confirmed_repository
from tadu.open_issue import open_issue
from tadu.proposal_error import ProposalError
from tadu.proposal_field import proposal_field
from tadu.propose_as_writer import propose_as_writer
from tadu.repository_api import RepositoryApi
from tadu.unmoved_head import unmoved_head

if TYPE_CHECKING:
    from tadu.github_sign_in import GithubSignIn
    from tadu.proposal_request import ProposalRequest
    from tadu.proposal_target import ProposalTarget


def propose_changes(
    sign_in: GithubSignIn, token: str | None, target: ProposalTarget, request: ProposalRequest
) -> str:
    """What to tell the person: what the request's mode made if they may push, else an issue.

    The mode is `pr`, `merge` or `direct` (see propose_as_writer), on the request's branch,
    else the repository's default branch.

    Everything goes to GitHub with their token, so GitHub holds them to their rights and
    names them the author. ProposalError when nothing could be made; SignedOutError when
    GitHub refuses the token. Nothing is sent without a token, or when the name now belongs to
    another repository than the one whose cards the person sees.
    """
    if token is None:
        msg = "GitHub could not be reached; try again"
        raise ProposalError(msg)
    api = RepositoryApi(sign_in.api_url, token, target.name)
    repository = api.get("")
    seen = repository.get("id")
    known = seen if isinstance(seen, int) else None
    if not confirmed_repository(sign_in, target.entry, target.name, known):
        msg = "GitHub gives this name to another repository than the one shown; tell the operator"
        raise ProposalError(msg)
    permissions = repository.get("permissions")
    default = request.branch or proposal_field(repository, "default_branch")
    if isinstance(permissions, dict) and permissions.get("push") is True:
        site = proposal_field(repository, "html_url")
        return propose_as_writer(api, default, site, request)
    # The issue shows the lines around each change: none that GitHub does not hold already.
    unmoved_head(api, default, request.changes)
    url = open_issue(api, request)
    return f"proposed: {url} (an issue, as you may not push; the card changes once it is done)"
