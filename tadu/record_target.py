"""Find the finding or check a writing command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.named_record_id import named_record_id
from tadu.read_json_folder import read_json_folder
from tadu.read_text_exact import read_text_exact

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
    files = {f.path.stem: f for f in read_json_folder(collection.directory, kind.folder)}
    readable = [stem for stem, file in files.items() if file.data is not None]
    file = files[named_record_id(readable, kind, text)]
    return dict(file.data or {}), read_text_exact(file.path)
