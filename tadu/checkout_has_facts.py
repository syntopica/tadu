"""Whether a checkout holds a fact collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    from pathlib import Path


def checkout_has_facts(top: Path) -> bool:
    """True when `top` has a collection that loads."""
    return bool(repository_collections(top)[0])
