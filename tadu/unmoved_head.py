"""The head a proposal's changes can be made on."""

from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

from tadu.base_moved import base_moved
from tadu.default_head import default_head
from tadu.proposal_error import ProposalError
from tadu.remote_blobs import remote_blobs

if TYPE_CHECKING:
    from tadu.file_change import FileChange
    from tadu.repository_api import RepositoryApi

MOVED = "the repository changed since the board last read it; refresh and try again"


def unmoved_head(api: RepositoryApi, branch: str, changes: list[FileChange]) -> tuple[str, str]:
    """The commit and tree at the head of `branch`, which holds the files as the changes found them.

    When any differs, ProposalError with status CONFLICT: the changes were made from
    something GitHub does not hold.
    """
    commit, tree = default_head(api, branch)
    if base_moved(changes, remote_blobs(api, tree)):
        raise ProposalError(MOVED, HTTPStatus.CONFLICT)
    return commit, tree
