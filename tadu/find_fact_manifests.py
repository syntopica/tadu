"""Find the fact collection manifests of one git checkout."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path

_LISTING = ("ls-files", "--cached", "--others", "--exclude-standard", "-z")


def find_fact_manifests(top: Path) -> tuple[Path, ...]:
    """The existing `tadu-facts.json` files, tracked or not yet, ignored ones left out, sorted.

    `()` when `top` is not under git: sealing needs history, so there is no collection.
    """
    try:
        listed = run_git(top, _LISTING).split("\0")
    except HistoryError:
        return ()
    found = {top / n for n in listed if n and PurePosixPath(n).name == FACT_MANIFEST}
    return tuple(sorted(p for p in found if p.is_file()))
