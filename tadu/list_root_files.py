"""List the files under an evidence root that a glob matches."""

from __future__ import annotations

import os
from pathlib import Path

from tadu.glob_matches import glob_matches


def list_root_files(root: Path, pattern: str) -> tuple[str, ...]:
    """POSIX paths under `root` matching `pattern`, sorted; `()` when `root` is missing.

    The walk starts at the glob's fixed leading folders and does not enter symlinked folders, so
    an archive is not read whole; a symlinked file is listed and its target checked on reading.
    """
    fixed: list[str] = []
    for part in pattern.split("/")[:-1]:
        if "*" in part or "?" in part:
            break
        fixed.append(part)
    found = []
    for folder, folders, files in os.walk(root.joinpath(*fixed)):
        folders.sort()
        relative = Path(folder).relative_to(root)
        found += [
            name
            for name in ((relative / file).as_posix() for file in files)
            if glob_matches(name, pattern)
        ]
    return tuple(sorted(found))
