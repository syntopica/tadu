"""Check that origin is one remote, and the one the workspace names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.history_error import HistoryError
from tadu.remote_identity import remote_identity
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def check_origin(root: Path, remote: str | None) -> None:
    """HistoryError unless git would fetch from and push to one same remote, `remote` when given.

    The addresses are the ones git really uses, after its own rewriting. No message shows one:
    an address may hold a password.
    """
    listing = ("remote", "get-url", "--all")
    fetched = run_git(root, (*listing, "origin")).splitlines()
    pushed = run_git(root, (*listing, "--push", "origin")).splitlines()
    if len(fetched) == 1 and len(pushed) == 1:
        named = {remote_identity(url) for url in (*fetched, *pushed, remote or fetched[0])}
        if len(named) == 1:
            return
    msg = (
        "origin is not the remote the workspace names"
        if remote
        else "origin fetches from and pushes to different places"
    )
    raise HistoryError(msg)
