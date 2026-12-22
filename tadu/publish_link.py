"""Publish one link on the workspace's remote branch."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.is_ancestor import is_ancestor
from tadu.link_commit import link_commit
from tadu.read_source_links import read_source_links
from tadu.run_remote_git import run_remote_git
from tadu.source_link_folder import SOURCE_LINK_FOLDER

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tadu.source_link import SourceLink

# the workspace's own pre-push hook may take minutes
_PUSH_SECONDS = 1800
# nothing but the one commit, whatever the config says
_PUSH = ("push", "--no-follow-tags", "--no-recurse-submodules")


def publish_link(
    directory: Path,
    edit: Callable[[tuple[SourceLink, ...]], SourceLink],
    message: str,
) -> SourceLink:
    """Commit and push the link `edit` makes of the remote's valid links, and return it.

    A push that fails on a branch that moved is tried once more, `edit` included. HistoryError
    when the change has not happened, or when that is not known.
    """
    tip = fetch_remote_tip(directory)
    retry = True
    while True:
        links, invalid = read_source_links(tip)
        # git would replace the file with a folder
        if (SOURCE_LINK_FOLDER, "not a folder") in invalid:
            msg = f"the link was not published: {SOURCE_LINK_FOLDER} on origin is not a folder"
            raise HistoryError(msg)
        link = edit(links)
        if link in links:
            return link
        commit = link_commit(tip, link, message)
        # the lease refuses a branch that went back or was deleted, so no commit comes back
        lease = f"--force-with-lease=refs/heads/{tip.branch}:{tip.commit}"
        push = (*_PUSH, lease, "origin", f"{commit}:refs/heads/{tip.branch}")
        try:
            run_remote_git(tip.root, push, seconds=_PUSH_SECONDS)
        except HistoryError:
            # git's own words are not read: they start with the remote's address
            try:
                found = fetch_remote_tip(directory)
                landed = is_ancestor(found.root, commit, found.commit)
            except HistoryError:
                msg = "not known whether the link was published; run the command again"
                raise HistoryError(msg) from None
            if not landed:
                if retry and found.commit != tip.commit:
                    tip, retry = found, False
                    continue
                msg = "the link was not published: git push to origin failed"
                raise HistoryError(msg) from None
        return link
