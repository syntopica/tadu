"""Find the fact collection manifests of one git checkout."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.list_checkout_files import list_checkout_files

if TYPE_CHECKING:
    from pathlib import Path


def find_fact_manifests(top: Path) -> tuple[Path, ...]:
    """The existing `tadu-facts.json` files, tracked or not yet, ignored ones left out, sorted.

    `()` when `top` is not under git: sealing needs history, so there is no collection.
    """
    found = {top / n for n in list_checkout_files(top) if PurePosixPath(n).name == FACT_MANIFEST}
    return tuple(sorted(p for p in found if p.is_file()))
