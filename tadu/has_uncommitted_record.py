"""Whether git would fail to show later what a model is about to judge."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.indexed_record import indexed_record
from tadu.run_git import run_git
from tadu.stored_record_paths import stored_record_paths

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.record_index import RecordIndex


def has_uncommitted_record(top: Path, index: RecordIndex, record_ids: tuple[str, ...]) -> bool:
    """True when a file of one of them is changed, new or ignored in the checkout `top`."""
    found = ((one, indexed_record(index, one)) for one in record_ids)
    paths = [str(p) for one, held in found if held for p in stored_record_paths(held[0], one)]
    listing = ("status", "--porcelain", "--ignored", "--untracked-files=all", "--")
    return bool(paths) and bool(run_git(top, (*listing, *paths)).strip())
