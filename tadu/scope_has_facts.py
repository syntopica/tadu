"""Whether a scope's checkouts hold a fact collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.repository_collections import repository_collections
from tadu.scope_checkouts import scope_checkouts

if TYPE_CHECKING:
    from tadu.scope import Scope


def scope_has_facts(scope: Scope) -> bool:
    """True when a checkout of `scope` has a collection that loads."""
    return any(repository_collections(top)[0] for top in scope_checkouts(scope))
