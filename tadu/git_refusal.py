"""Why git does not read a checkout that is there."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path

NO_CHECKOUT = "not a git repository (or any"


def git_refusal(root: Path) -> str | None:
    """What git says when it cannot list a checkout at or above `root`, such as one of another user.

    None when it can, without git, and outside a checkout: only there is it right that nothing
    git knows about is checked. Reads the index alone, so it costs little in a large checkout.
    """
    full = root.resolve()
    if not any((folder / ".git").exists() for folder in (full, *full.parents)):
        return None
    # writes: nothing; shutil.which only looks git up on PATH
    if shutil.which("git") is None:
        return None
    try:
        run_git(root, ("ls-files", "-z", "--", FACT_MANIFEST))
    except HistoryError as error:
        return None if str(error).startswith(NO_CHECKOUT) else str(error)
    return None
