"""The line `prime` prints about the assessments of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.record_id_is import record_id_is

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def prime_assessment_line(collection: FactCollection, where: str) -> str | None:
    """That opinions exist and where to start, without a number; None when it holds none."""
    files = (collection.directory / ASSESSMENT_KIND.folder).glob("*.json")
    if not any(record_id_is(f.stem, ASSESSMENT_KIND.prefix) for f in files):
        return None
    return (
        f"Model opinions ({where}): asked to judge a record, start from "
        f"`tadu assessment brief ID --dir {where}` and read no opinion first. "
        f"What needs another look: `tadu assessment list --dir {where}`."
    )
