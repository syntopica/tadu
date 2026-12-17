"""Where a finding or check lives."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection
    from tadu.record_kind import RecordKind


def record_path(collection: FactCollection, kind: RecordKind, record_id: str) -> Path:
    """`<dir>/<folder of its kind>/<id>.json`."""
    return collection.directory / kind.folder / f"{record_id}.json"
