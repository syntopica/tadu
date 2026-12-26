"""The file that says where the move of one task was going."""

from __future__ import annotations

import hashlib
import os
from typing import TYPE_CHECKING

from tadu.state_directory import state_directory

if TYPE_CHECKING:
    from pathlib import Path


def stopped_move_path(source: Path, task_id: str) -> Path:
    """`moves/<sha256 of the resolved todo folder and the id>.json` in the state directory."""
    name = hashlib.sha256(os.fsencode(source.resolve() / task_id)).hexdigest()
    return state_directory() / "moves" / f"{name}.json"
