"""Which fact files can be read and which can be checked in full."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_record_findings import fact_record_findings

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile

_Pairs = tuple[tuple["FactFile", dict[str, object]], ...]


def fact_file_soundness(
    files: tuple[FactFile, ...], collection: FactCollection
) -> tuple[_Pairs, _Pairs]:
    """The files with a record (all but V001), then those also not from a newer tadu (no V002).

    Each file's record findings are computed once.
    """
    readable, sound = [], []
    for file in files:
        codes = {f.code for f in fact_record_findings(file, collection)}
        if file.data is not None and "V001" not in codes:
            readable.append((file, file.data))
            if "V002" not in codes:
                sound.append((file, file.data))
    return tuple(readable), tuple(sound)
