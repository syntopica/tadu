"""Start a new finding, check or assessment."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

    from tadu.record_kind import RecordKind


def new_record(args: argparse.Namespace, kind: RecordKind) -> dict[str, object]:
    """A new id and every key given, `false` and 0 included; `created` is today."""
    # keys: the kind names each key once
    given = {key: getattr(args, key, None) for key in kind.keys if key not in kind.managed}
    return {
        "tadu": 2,
        "id": f"{kind.prefix}{uuid.uuid4()}",
        "record": kind.name,
        **{key: value for key, value in given.items() if value not in (None, "", [])},
        "created": args.today.isoformat(),
        "created_by": args.by,
    }
