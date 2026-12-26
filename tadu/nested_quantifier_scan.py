"""A walk over a parsed regular expression looking for a repeat that can hang the match."""

from __future__ import annotations

from itertools import pairwise
from re import _constants as constants  # type: ignore[attr-defined]
from typing import TYPE_CHECKING, Any

from tadu.alternatives_overlap import alternatives_overlap

if TYPE_CHECKING:
    from collections.abc import Callable

_REPEATS = (constants.MAX_REPEAT, constants.MIN_REPEAT)
# never backtracked into
_ONCE = (constants.POSSESSIVE_REPEAT, constants.ATOMIC_GROUP)
# the sub-patterns each opcode holds, read from its argument as `re._parser` lays it out
_CHILDREN: dict[object, Callable[[Any], list[Any]]] = {  # type: ignore[explicit-any]
    constants.SUBPATTERN: lambda av: [av[3]],
    constants.BRANCH: lambda av: list(av[1]),
    constants.ASSERT: lambda av: [av[1]],
    constants.ASSERT_NOT: lambda av: [av[1]],
    constants.GROUPREF_EXISTS: lambda av: [c for c in av[1:] if c is not None],
}


class NestedQuantifierScan:
    """Finds a repeat that can run more than once and holds another, or overlapping alternatives."""

    def found_in(self, tree: Any, *, inside: bool = False) -> bool:  # type: ignore[explicit-any]  # noqa: ANN401 - sre's tree
        """Whether `tree` (a parsed pattern) nests repeats; `inside` when a repeat surrounds it."""
        if any(
            left in _REPEATS
            and right in _REPEATS
            and a[1] == b[1] == constants.MAXREPEAT
            # `a*a*`: many ways to share one run of letters, and never needed
            and a[2].data == b[2].data
            for (left, a), (right, b) in pairwise(tree)
        ):
            return True
        return any(self._item(op, av, inside=inside) for op, av in tree)

    def _item(self, op: object, av: Any, *, inside: bool) -> bool:  # type: ignore[explicit-any]  # noqa: ANN401
        if op in _REPEATS:
            return inside or self.found_in(av[2], inside=av[1] > 1)
        if op in _ONCE:
            return self.found_in(av if op is constants.ATOMIC_GROUP else av[2])
        if inside and op is constants.BRANCH and alternatives_overlap(av[1]):
            return True
        children = _CHILDREN.get(op, lambda _: [])
        return any(self.found_in(child, inside=inside) for child in children(av))
