"""Whether a scope's checkouts hold a fact collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_has_facts import checkout_has_facts
from tadu.scope_checkouts import scope_checkouts

if TYPE_CHECKING:
    from tadu.scope import Scope


def scope_has_facts(scope: Scope) -> bool:
    """True when a checkout of `scope` has a collection that loads."""
    return any(checkout_has_facts(top) for top in scope_checkouts(scope))
