"""Decide what a folder os.walk cannot list means."""

from __future__ import annotations

from pathlib import Path

from tadu.unreadable_file_error import UnreadableFileError


def raise_unless_missing(error: OSError) -> None:
    """UnreadableFileError, unless the folder does not exist: that is an empty one."""
    if not isinstance(error, FileNotFoundError):
        raise UnreadableFileError(Path(error.filename), error.strerror or str(error)) from error
