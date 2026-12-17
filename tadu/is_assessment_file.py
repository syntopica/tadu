"""Tell the assessments of a collection from the documents a scan reads."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.fact_layout import FACT_MANIFEST
from tadu.record_id_is import record_id_is

if TYPE_CHECKING:
    from pathlib import Path


def is_assessment_file(path: Path) -> bool:
    """True for `<collection>/assessments/a-<uuid>.json`, of any collection on this machine."""
    return (
        path.suffix == ".json"
        # path-name: a collection names its files by id
        and record_id_is(path.stem, ASSESSMENT_KIND.prefix)
        # path-name: the folder's name is what the format fixes
        and path.parent.name == ASSESSMENT_KIND.folder
        and (path.parent.parent / FACT_MANIFEST).is_file()
    )
