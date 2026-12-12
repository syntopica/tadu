"""Resolve a path, or fail as evidence."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError

if TYPE_CHECKING:
    from pathlib import Path


def resolved_path(path: Path, code: str, what: str) -> Path:
    """`path.resolve()`; an `EvidenceError` of `code` naming `what` when it cannot be resolved.

    A symlink loop is a RuntimeError before Python 3.13 and an OSError after; a NUL byte is a
    ValueError.
    """
    try:
        return path.resolve()
    except (OSError, RuntimeError, ValueError) as error:
        msg = f"{what} {path} cannot be resolved ({error})"
        raise EvidenceError(code, msg) from error
