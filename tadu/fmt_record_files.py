"""Rewrite the findings, checks and assessments of a collection that are not in canonical form."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.read_record_files import read_record_files
from tadu.record_problems import record_problems
from tadu.rewrite_fact_file import rewrite_fact_file
from tadu.stored_record_kinds import STORED_RECORD_KINDS

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fmt_record_files(collection: FactCollection, *, write: bool) -> tuple[Path, ...]:
    """The files rewritten (or that would be); one that is broken or newer is left alone.

    What is compared and replaced is the one text that was parsed, so a change saved meanwhile
    stops the rewrite.
    """
    done = []
    for kind in STORED_RECORD_KINDS.values():
        for file in read_record_files(collection.directory, kind):
            if file.data is None or record_problems(file.data, kind, collection)[0]:
                continue
            canonical = canonical_fact_text(file.data, kind.keys)
            if file.text.replace("\r\n", "\n") == canonical:
                continue
            done.append(file.path)
            if write:
                rewrite_fact_file(file.path, canonical, file.text)
    return tuple(done)
