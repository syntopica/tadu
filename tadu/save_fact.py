"""Write a fact file, or plan to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.create_file_exclusively import create_file_exclusively
from tadu.fact_float_paths import fact_float_paths
from tadu.fact_path import fact_path
from tadu.fact_problems import fact_problems
from tadu.fact_write_error import FactWriteError
from tadu.read_text_exact import read_text_exact
from tadu.rewrite_fact_file import rewrite_fact_file
from tadu.same_fact_file import same_fact_file

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def save_fact(  # noqa: PLR0913 - the brief fixes four keywords; `before` guards the rewrite
    collection: FactCollection,
    fact: dict[str, object],
    *,
    previous: Path | None,
    write: bool,
    before: str | None = None,
) -> Path:
    """Validate `fact` and write it where its state puts it; the path, written or planned.

    A new file or a move is created exclusively and `previous` is removed only once the
    destination exists; a destination that already holds the same fact is a rerun after an
    interrupted move. `before` is the text of `previous` as read, for the in-place guard.
    FactWriteError for a refused fact or a different file in the way.
    """
    problems = (
        *fact_problems(fact, collection),
        *(f"{p}: must not be a float; numbers are strings" for p in fact_float_paths(fact)),
    )
    if problems:
        raise FactWriteError(problems)
    target = fact_path(collection, fact)
    if not write:
        return target
    text = canonical_fact_text(fact)
    if previous == target:
        rewrite_fact_file(target, text, read_text_exact(target) if before is None else before)
        return target
    # writes: the state folder of a fact, made on its first write
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        create_file_exclusively(target, text)
    except FileExistsError:
        if not same_fact_file(target, fact):
            msg = f"{target}: already exists with different content"
            raise FactWriteError((msg,)) from None
    if previous is not None:
        # writes: the old file goes only after the destination exists, so a crash keeps the fact
        previous.unlink(missing_ok=True)
    return target
