"""Whether a fact is verified on disk."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_fact_files import read_fact_files

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def has_verified_copy(collection: FactCollection, record_id: str) -> bool:
    """True when any file of `record_id` is, as after a `verify` that stopped half-way."""
    return any(
        file.data is not None
        and file.data.get("id") == record_id
        and file.data.get("state") == "verified"
        for file in read_fact_files(collection)
    )
