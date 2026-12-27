"""Tell the person running the board something, once."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.tell_operator import tell_operator

if TYPE_CHECKING:
    from tadu.access_store import AccessStore


def warn_operator(store: AccessStore, warning: str) -> None:
    """Write the warning to the operator's standard error the first time it comes up."""
    if store.first_warning(warning):
        tell_operator(f"tadu board: warning: {warning}")
