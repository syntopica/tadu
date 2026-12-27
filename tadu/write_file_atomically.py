"""Replace a file's content so a failure never leaves it partly written."""

from __future__ import annotations

import stat
from typing import TYPE_CHECKING

from tadu.sync_directory import sync_directory
from tadu.write_temp_sibling import write_temp_sibling

if TYPE_CHECKING:
    from pathlib import Path

from tadu.leftover_patterns import REPOSITORY_TEMPORARY
from tadu.remove_stale_temporaries import remove_stale_temporaries


def write_file_atomically(target: Path, text: str) -> None:
    """Write `text` to a sibling temp file, fsync it, then rename it over `target`.

    A symbolic link stays one: the file it leads to is replaced. Temporary files that earlier writes were killed before renaming are removed afterwards.
    """
    target = target.resolve()
    mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else None
    temporary = write_temp_sibling(target, text, mode)
    try:
        temporary.replace(target)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    sync_directory(target.parent)
    remove_stale_temporaries(target.parent, REPOSITORY_TEMPORARY)
