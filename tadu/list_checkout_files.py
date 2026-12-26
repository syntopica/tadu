"""List the files of a git checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path

_LISTING = ("ls-files", "--cached", "--others", "--exclude-standard", "-z")


def list_checkout_files(top: Path, pathspec: str = ".") -> tuple[str, ...]:
    """The POSIX paths git lists under `top`: tracked or not yet, ignored ones left out.

    Only those `pathspec` matches, when it is given.     `()` when `top` is not under git. A
    tracked file deleted from disk is still listed.
    """
    try:
        listed = run_git(top, (*_LISTING, "--", pathspec)).split("\0")
    except HistoryError:
        return ()
    return tuple(n for n in listed if n)
