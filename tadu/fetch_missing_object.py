"""Get an object that a partial clone left on the remote."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_remote_git import run_remote_git

if TYPE_CHECKING:
    from pathlib import Path


def fetch_missing_object(root: Path, spec: str) -> bool:
    """Whether git has the object `spec` names now; False when its commit has no such path.

    Git fetches it from the remote if need be, within the time limit of run_remote_git.
    HistoryError when that fails: an object git cannot get is not an absent file. Git's own
    words are dropped, since they may quote an address with a password.
    """
    try:
        run_remote_git(root, ("--no-replace-objects", "cat-file", "-e", spec))
    except HistoryError as error:
        commit = spec.partition(":")[0]
        absent = (f"' does not exist in '{commit}'", f"' exists on disk, but not in '{commit}'")
        said = str(error)
        if said.startswith("path '") and said.endswith(absent):
            return False
        msg = f"git does not have {spec} and could not fetch it"
        raise HistoryError(msg) from None
    return True
