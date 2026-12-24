"""Fetch one branch of a checkout's origin, touching nothing but refs/remotes."""

from __future__ import annotations

from pathlib import Path

from tadu.check_branch_name import check_branch_name
from tadu.check_origin import check_origin
from tadu.fetched_env import FETCHED_ENV
from tadu.history_error import HistoryError
from tadu.remote_default_branch import remote_default_branch
from tadu.remote_tip import RemoteTip
from tadu.run_git import run_git
from tadu.run_remote_git import run_remote_git

# no FETCH_HEAD, tags or submodules, and no refspec of the config, which could move local refs
_FETCH = ("fetch", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules", "--refmap=")
# a clone without folders gets those of the commit here, where git has a time limit
_FOLDERS = ("--no-replace-objects", "rev-list", "--no-walk", "--objects", "--quiet")


def fetch_remote_tip(
    directory: Path, remote: str | None = None, branch: str | None = None
) -> RemoteTip:
    """The commit `branch` (default: the remote's default branch) has on origin now.

    HistoryError when origin is not `remote`, cannot be reached, or has no such branch. Git's
    own words for a network failure are dropped: they may quote an address with a password.
    """
    if not directory.is_dir():
        msg = f"no checkout at {directory}"
        raise HistoryError(msg)
    said = run_git(directory, ("rev-parse", "--show-prefix", "--show-toplevel"))
    place, _, top = said.partition("\n")
    root = Path(top.removesuffix("\n"))
    check_origin(root, remote)
    if branch is None:
        try:
            branch = remote_default_branch(root)
        except HistoryError:
            msg = "origin could not be reached"
            raise HistoryError(msg) from None
    check_branch_name(root, branch)
    tracking = f"refs/remotes/origin/{branch}"
    try:
        run_remote_git(root, (*_FETCH, "origin", f"+refs/heads/{branch}:{tracking}"))
        run_remote_git(root, (*_FOLDERS, "--filter=blob:none", tracking))
    except HistoryError:
        msg = f"could not fetch {branch} from origin"
        raise HistoryError(msg) from None
    found = run_git(root, ("rev-parse", "--verify", f"{tracking}^{{commit}}"), env=FETCHED_ENV)
    return RemoteTip(root, branch, found.strip(), place)
