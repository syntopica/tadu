"""Whether a value is the id of a record kind."""

from __future__ import annotations

import re

_UUID4 = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


def record_id_is(value: object, prefix: str) -> bool:
    """True for `prefix` and a lowercase UUID4, as in `n-` or `c-` ids."""
    return (
        isinstance(value, str)
        and value.startswith(prefix)
        and _UUID4.fullmatch(value.removeprefix(prefix)) is not None
    )
