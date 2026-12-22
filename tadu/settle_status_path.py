"""The file of one workspace's last settle."""

from __future__ import annotations

import hashlib
import os
from typing import TYPE_CHECKING

from tadu.state_directory import state_directory

if TYPE_CHECKING:
    from pathlib import Path


def settle_status_path(workspace: Path) -> Path:
    """`settle/<sha256 of the resolved workspace path>.json` in the state directory."""
    name = hashlib.sha256(os.fsencode(workspace.resolve())).hexdigest()
    return state_directory() / "settle" / f"{name}.json"
