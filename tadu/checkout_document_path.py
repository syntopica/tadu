"""Resolve a scanned document inside its checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def checkout_document_path(top: Path, name: Path) -> Path | None:
    """`top / name` when it is a file that stays inside `top` (symlinks followed), else None."""
    path = top / name
    return path if path.resolve().is_relative_to(top.resolve()) and path.is_file() else None
