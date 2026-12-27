"""Find the fact collection manifests of one git checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.list_checkout_files import list_checkout_files
from tadu.path_leads_out import path_leads_out
from tadu.signed_in_login import SIGNED_IN_LOGIN

if TYPE_CHECKING:
    from pathlib import Path


def find_fact_manifests(top: Path) -> tuple[Path, ...]:
    """The existing `tadu-facts.json` files, tracked or not yet, ignored ones left out, sorted.

    `()` when `top` is not under git: sealing needs history, so there is no collection.
    For a signed-in person, a manifest that a link leads out of the checkout is left out too.
    """
    found = {top / n for n in list_checkout_files(top, f":(glob)**/{FACT_MANIFEST}")}
    if SIGNED_IN_LOGIN.get() is not None:
        found = {path for path in found if not path_leads_out(top.resolve(), path)}
    return tuple(sorted(p for p in found if p.is_file()))
