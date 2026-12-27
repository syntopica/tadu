"""Remove files whose content is kept elsewhere, but only the content that was read."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.read_text_exact import read_text_exact
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def remove_unchanged(files: Iterable[tuple[Path, str]]) -> bool:
    """Remove each (path, text read) that still matches; False after reporting one kept.

    Last to first: TODO.md, which comes first, is what every command recognises a migration to
    finish by, so a run that stops never leaves an archived year on its own.
    """
    changed = []
    for path, text in reversed(tuple(files)):
        try:
            same = read_text_exact(path) == text
        except UnreadableFileError:
            same = False
        if same:
            # writes: a converted format 1 file, once the task backlog holds everything it holds
            path.unlink()
        else:
            changed.append(path)
            print(
                f"tadu migrate: {path}: changed while it was converted, so it was kept; "
                "run tadu migrate again to bring in the change",
                file=sys.stderr,
            )
    return not changed
