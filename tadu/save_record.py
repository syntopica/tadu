"""Write a finding, check or assessment, or plan to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.create_file_exclusively import create_file_exclusively
from tadu.fact_write_error import FactWriteError
from tadu.record_path import record_path
from tadu.record_problems import record_problems
from tadu.rewrite_fact_file import rewrite_fact_file
from tadu.stored_record_kinds import STORED_RECORD_KINDS

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def save_record(
    collection: FactCollection,
    record: dict[str, object],
    *,
    before: str | None,
    write: bool,
) -> Path:
    """Validate `record` and write it; the path, written or planned.

    `before` is the text the file held when read, None for a new record. FactWriteError for a
    refused record or a file that changed since.
    """
    kind = STORED_RECORD_KINDS.get(str(record.get("record")))
    if kind is None:
        msg = f"record: must be {', '.join(STORED_RECORD_KINDS)}; fix the file by hand"
        raise FactWriteError((msg,))
    broken, undeclared = record_problems(record, kind, collection)
    if broken or undeclared:
        raise FactWriteError((*broken, *undeclared))
    target = record_path(collection, kind, str(record["id"]))
    text = canonical_fact_text(record, kind.keys)
    if write and before is None:
        # writes: the kind's folder, made on its first record
        target.parent.mkdir(parents=True, exist_ok=True)
        create_file_exclusively(target, text)
    elif write and before is not None:
        rewrite_fact_file(target, text, before)
    return target
