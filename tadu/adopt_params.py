"""The task options of `adopt --title`: those of `add` it takes."""

from __future__ import annotations

from tadu.add_operation import ADD_OPERATION

ADOPT_PARAMS = tuple(p for p in ADD_OPERATION.params if p.name not in ("title", "no_id"))
