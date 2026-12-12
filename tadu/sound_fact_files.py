"""The fact files the per-fact checks apply to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_record_findings import fact_record_findings

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile

_STOPPING = ("V001", "V002")


def sound_fact_files(
    files: tuple[FactFile, ...],
    collection: FactCollection,
    stopping: tuple[str, ...] = _STOPPING,
) -> tuple[tuple[FactFile, dict[str, object]], ...]:
    """Each file with its record, leaving out one whose findings include a `stopping` code.

    By default that is an unreadable or invalid file and one from a newer tadu.
    """
    return tuple(
        (file, file.data)
        for file in files
        if file.data is not None
        and not any(f.code in stopping for f in fact_record_findings(file, collection))
    )
