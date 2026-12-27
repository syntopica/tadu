"""Decide whether the folder a migration stages its files in is free."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from tadu.leftover_patterns import MIGRATION_STAGING

if TYPE_CHECKING:
    from pathlib import Path

STAGED = re.compile(r"tadu\.json|(?:open|closed)(?:/t-[^/]+\.json)?")


def staging_refusal(root: Path) -> str | None:
    """Why not: it holds what no migration writes there, so starting over would delete it. Or None."""
    staging = root / MIGRATION_STAGING
    if staging.is_symlink() or staging.is_file():
        return f"{MIGRATION_STAGING} is not a folder of tadu; move it away first"
    for path in sorted(staging.rglob("*")):
        name = path.relative_to(staging).as_posix()
        if path.is_symlink() or not STAGED.fullmatch(name):
            return f"{MIGRATION_STAGING}/{name} is not a file of tadu; move it away first"
    return None
