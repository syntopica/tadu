"""The permission bits a system keeps for a file."""

import sys


def stored_mode(asked: int) -> int:
    """`asked`; on Windows, which has only a read-only flag, those of any writable file."""
    return 0o666 if sys.platform == "win32" else asked
