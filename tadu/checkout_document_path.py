"""Resolve a scanned document inside its checkout."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def checkout_document_path(top: Path, name: Path) -> Path | None:
    """`top / name` when it is a file that stays inside `top` (symlinks followed), else None.

    None too when the file is gone. OSError when the path cannot be resolved, as in a symlink
    loop, so every Python version reports it alike.
    """
    path = top / name
    try:
        inside = path.resolve(strict=True).is_relative_to(top.resolve())
    except FileNotFoundError:
        return None
    except (RuntimeError, ValueError) as error:  # RuntimeError: a symlink loop before 3.13
        message = f"{path} cannot be resolved ({error})"
        raise OSError(message) from error
    return path if inside and path.is_file() else None
