"""The git checkouts a scope's backlog roots lie in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_top import checkout_top
from tadu.ordered_reads import ordered_reads
from tadu.scope_roots import scope_roots

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.scope import Scope


def scope_checkouts(scope: Scope) -> tuple[Path, ...]:
    """Each distinct checkout root above a root of `scope_roots`, in order; a root outside git has none."""
    roots = tuple(root for root in scope_roots(scope).values() if root.is_dir())
    tops = ordered_reads(checkout_top, roots)
    # keys: drops a checkout reached through two roots, on purpose.
    return tuple(dict.fromkeys(top for top in tops if top is not None))
