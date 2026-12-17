"""Rewrite the fact files of a checkout that are not in canonical form."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_fmt_text import fact_fmt_text
from tadu.fmt_record_files import fmt_record_files
from tadu.read_fact_files import read_fact_files
from tadu.repository_collections import repository_collections
from tadu.rewrite_fact_file import rewrite_fact_file

if TYPE_CHECKING:
    from pathlib import Path


def fmt_fact_files(top: Path, *, write: bool) -> tuple[Path, ...]:
    """The fact, finding and check files rewritten (or, without `write`, that would be).

    FactWriteError when a file changed while tadu worked. Only a file whose normal form, so its seal, stays the same is rewritten; any other is left alone.
    """
    done: list[Path] = []
    for collection in repository_collections(top)[0]:
        for file in read_fact_files(collection):
            if file.data is None:
                continue
            text = file.path.read_text(encoding="utf-8")
            rewritten = fact_fmt_text(collection, file.data, text)
            if rewritten is None:
                continue
            done.append(file.path)
            if write:
                rewrite_fact_file(file.path, rewritten, text)
        done += fmt_record_files(collection, write=write)
    return tuple(done)
