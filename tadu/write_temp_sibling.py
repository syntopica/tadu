"""Write a file's next content beside it, durably, before it takes the file's place."""

from __future__ import annotations

import os
import secrets
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def write_temp_sibling(target: Path, text: str, mode: int | None) -> Path:
    """A temporary file in the target's directory holding `text`, flushed to disk, with `mode`.

    Without a mode it has the one the system gives a new file (its umask). With one, only its
    owner can read it until it has it.
    The caller moves it into place, and removes it when that fails.
    """
    # path-name: only names the temporary file beside the target.
    temporary = target.parent / f".{target.name}.{secrets.token_hex(4)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = os.open(temporary, flags, 0o666 if mode is None else 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        if mode is not None:
            temporary.chmod(mode)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    return temporary
