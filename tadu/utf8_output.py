"""Write UTF-8 on Windows too when the output goes to a file or a program."""

from __future__ import annotations

import io
import os
import sys


def utf8_output() -> None:
    """Switch both streams to UTF-8 on Windows, unless PYTHONIOENCODING names an encoding.

    A Windows terminal gets Unicode as it is, but a redirected stream gets the system's code
    page before Python 3.15, and `--json` in a code page is not JSON.
    """
    if sys.platform == "win32" and not os.environ.get("PYTHONIOENCODING"):
        for stream in (sys.stdout, sys.stderr):
            if isinstance(stream, io.TextIOWrapper):
                stream.reconfigure(encoding="utf-8")
