"""The git checkouts a scope's backlog roots lie in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_top import checkout_top
from tadu.scope_roots import scope_roots

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.scope import Scope


def scope_checkouts(scope: Scope) -> tuple[Path, ...]:
    """Each distinct checkout root above a root of `scope_roots`, in order; a root outside git has none."""
    tops = (checkout_top(root) if root.is_dir() else None for root in scope_roots(scope).values())
    # keys: drops a checkout reached through two roots, on purpose.
    return tuple(dict.fromkeys(top for top in tops if top is not None))
