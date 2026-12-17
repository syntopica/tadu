"""Rewrite the fact files of a checkout that are not in canonical form."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING

from tadu.backlog_lock import backlog_lock
from tadu.fact_fmt_text import fact_fmt_text
from tadu.fmt_record_files import fmt_record_files
from tadu.read_fact_files import read_fact_files
from tadu.repository_collections import repository_collections
from tadu.rewrite_fact_file import rewrite_fact_file

if TYPE_CHECKING:
    from pathlib import Path


def fmt_fact_files(top: Path, *, write: bool, held: Path | None = None) -> tuple[Path, ...]:
    """The fact, finding, check and assessment files rewritten (or, without `write`, that would be).

    It writes under each collection's lock, as every command that saves a record does; `held` is
    the directory whose lock the caller has already. FactWriteError when a file changed while tadu
    worked. Only a file whose normal form, so its seal, stays the same is rewritten.
    """
    done: list[Path] = []
    for collection in repository_collections(top)[0]:
        free = held is None or not collection.directory.samefile(held)
        lock = backlog_lock(collection.directory) if write and free else contextlib.nullcontext()
        with lock:
            for file in read_fact_files(collection):
                if file.data is None:
                    continue
                text = file.text.replace("\r\n", "\n")
                rewritten = fact_fmt_text(collection, file.data, text)
                if rewritten is None:
                    continue
                done.append(file.path)
                if write:
                    rewrite_fact_file(file.path, rewritten, file.text)
            done += fmt_record_files(collection, write=write)
    return tuple(done)
