"""The SHA-256 of the file a source names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.fact_write_error import FactWriteError
from tadu.file_sha256 import file_sha256
from tadu.resolve_evidence_path import resolve_evidence_path

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def fact_source_hash(collection: FactCollection, source: dict[str, object]) -> str:
    """The hash of the source's file; FactWriteError when it is outside its root or unreadable."""
    try:
        return file_sha256(resolve_evidence_path(collection, source))
    except EvidenceError as error:
        raise FactWriteError((f"path: {error.message}",)) from error
    except OSError as error:
        raise FactWriteError((f"path: {error}",)) from error
