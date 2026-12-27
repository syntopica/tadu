"""Tell whether following symbolic links from a path ends outside a folder."""

from __future__ import annotations

import os
from pathlib import Path

from tadu.linked_paths import linked_paths


def path_leads_out(top: Path, path: Path) -> bool:
    """Whether `path`, or anything reached from it through links, is really outside `top`.

    A link that stays inside is followed into what it names, since that may hold another link.
    `top` is a resolved path.
    """
    waiting, seen = [path], set[Path]()
    while waiting:
        real = Path(os.path.realpath(waiting.pop()))  # unlike resolve(), never raises on a loop
        if not real.is_relative_to(top):
            return True
        if real not in seen:
            seen.add(real)
            waiting += linked_paths(real)
    return False
