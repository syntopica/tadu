"""Find the finding, check or assessment a writing command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.named_record_id import named_record_id
from tadu.read_record_files import read_record_files

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_kind import RecordKind


def record_target(
    collection: FactCollection, kind: RecordKind, text: str
) -> tuple[dict[str, object], str]:
    """The record an id or unique prefix names in `collection`, and its file's text.

    A file is found by its name, so one that breaks the format can be repaired with `set`.
    """
    # keys: one folder, so each file name comes once
    files = {f.path.stem: f for f in read_record_files(collection.directory, kind)}
    readable = [stem for stem, file in files.items() if file.data is not None]
    file = files[named_record_id(readable, kind, text)]
    return dict(file.data or {}), file.text
