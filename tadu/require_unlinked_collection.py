"""Refuse a fact collection that symbolic links lead out of."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.fact_write_error import FactWriteError
from tadu.link_refusal import link_refusal
from tadu.stored_record_kinds import STORED_RECORD_KINDS

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def require_unlinked_collection(collection: FactCollection) -> None:
    """FactWriteError when a folder of its facts or records is a link, or holds one."""
    names = (FACT_OPEN, FACT_CLOSED, *(kind.folder for kind in STORED_RECORD_KINDS.values()))
    if refusal := link_refusal(collection.directory, [collection.directory / n for n in names]):
        raise FactWriteError((f"{collection.directory}: {refusal}",))
