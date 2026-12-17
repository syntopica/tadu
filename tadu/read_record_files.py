"""Read the files of one kind of record in a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_json_folder import read_json_folder
from tadu.record_id_is import record_id_is

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_file import FactFile
    from tadu.record_kind import RecordKind


def read_record_files(directory: Path, kind: RecordKind) -> tuple[FactFile, ...]:
    """Every JSON file of the kind's folder, but of `assessments/` only those an id names.

    A collection could hold a folder of that name before assessments existed.
    """
    files = read_json_folder(directory, kind.folder)
    if kind.name != "assessment":
        return files
    return tuple(f for f in files if record_id_is(f.path.stem, kind.prefix))
