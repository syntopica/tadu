"""The SHA-256 of a file's bytes."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def file_sha256(path: Path) -> str:
    """Lowercase hex digest of the file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()
