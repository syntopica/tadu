"""Resolve a full fact id or a unique prefix."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.fact_index import FactIndex

_PREFIX = re.compile(r"f-[0-9a-f]{8}[0-9a-f-]*")


def resolve_fact_id(index: FactIndex, text: str) -> str | tuple[str, ...]:
    """The full id when exactly one matches, else the sorted candidates (empty when none)."""
    if not _PREFIX.fullmatch(text):
        return ()
    found = tuple(sorted(i for i in index.facts if i.startswith(text)))
    return found[0] if len(found) == 1 else found
