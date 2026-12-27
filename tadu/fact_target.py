"""Find the fact a command names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.fact_write_error import FactWriteError
from tadu.named_fact_id import named_fact_id
from tadu.read_fact_files import read_fact_files

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_target(
    collection: FactCollection, text: str, *, split: bool = False
) -> tuple[dict[str, object], Path, str]:
    """The fact an id or unique prefix names, its file and the text it was read from.

    FactUsageError for none. FactWriteError for one whose file has another name, and for one in
    both open/ and closed/, as a stopped close leaves it, unless `split`: then it is the open one.
    """
    found = named_fact_id(build_fact_index((collection,)), text)
    held = [
        (file.data, file.path, file.text)
        for file in read_fact_files(collection)
        if file.data is not None and file.data.get("id") == found
    ]
    for _, path, _ in held:
        # path-name: a fact file is named after its id
        if path.stem != found:
            msg = f"{path}: holds {found}, so its name must be {found}.json; rename or delete it"
            raise FactWriteError((msg,))
    if not held:
        msg = f"{found}: changed while tadu read it; run again"
        raise FactWriteError((msg,))
    if len(held) > 1 and not split:
        msg = (
            f"{found}: in open/ and closed/, as a command that stopped halfway leaves it; run that "
            "tadu fact verify, refute or drop again to finish it"
        )
        raise FactWriteError((msg,))
    return held[0]
