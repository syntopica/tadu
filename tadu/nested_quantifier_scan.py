"""A walk over a parsed regular expression looking for a repeat inside a repeat."""

from __future__ import annotations

from re import _constants as constants  # type: ignore[attr-defined]
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

_REPEATS = (constants.MAX_REPEAT, constants.MIN_REPEAT)
# the sub-patterns each opcode holds, read from its argument as `re._parser` lays it out
_CHILDREN: dict[object, Callable[[Any], list[Any]]] = {  # type: ignore[explicit-any]
    constants.SUBPATTERN: lambda av: [av[3]],
    constants.BRANCH: lambda av: list(av[1]),
    constants.ASSERT: lambda av: [av[1]],
    constants.ASSERT_NOT: lambda av: [av[1]],
    constants.GROUPREF_EXISTS: lambda av: [c for c in av[1:] if c is not None],
}


class NestedQuantifierScan:
    """Finds a repeat that can run more than once and holds another repeat."""

    def found_in(self, tree: Any, *, inside: bool = False) -> bool:  # type: ignore[explicit-any]  # noqa: ANN401 - sre's tree
        """Whether `tree` (a parsed pattern) nests repeats; `inside` when a repeat surrounds it."""
        return any(self._item(op, av, inside=inside) for op, av in tree)

    def _item(self, op: object, av: Any, *, inside: bool) -> bool:  # type: ignore[explicit-any]  # noqa: ANN401
        if op in _REPEATS:
            return inside or self.found_in(av[2], inside=av[1] > 1)
        if op is constants.POSSESSIVE_REPEAT:
            return self.found_in(av[2])
        if op is constants.ATOMIC_GROUP:
            return self.found_in(av)
        children = _CHILDREN.get(op)
        return children is not None and any(
            self.found_in(child, inside=inside) for child in children(av)
        )
