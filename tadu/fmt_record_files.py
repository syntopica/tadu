"""Rewrite the findings and checks of a collection that are not in canonical form."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.read_json_folder import read_json_folder
from tadu.record_kinds import RECORD_KINDS
from tadu.record_problems import record_problems
from tadu.rewrite_fact_file import rewrite_fact_file

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fmt_record_files(collection: FactCollection, *, write: bool) -> tuple[Path, ...]:
    """The files rewritten (or that would be); one that is broken or newer is left alone."""
    done = []
    for kind in RECORD_KINDS.values():
        for file in read_json_folder(collection.directory, kind.folder):
            if file.data is None or record_problems(file.data, kind, collection)[0]:
                continue
            text = file.path.read_text(encoding="utf-8")
            canonical = canonical_fact_text(file.data, kind.keys)
            if text == canonical:
                continue
            done.append(file.path)
            if write:
                rewrite_fact_file(file.path, canonical, text)
    return tuple(done)
