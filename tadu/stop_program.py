"""End a program and whatever it started."""

from __future__ import annotations

import os
import signal
import sys
from contextlib import suppress
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import subprocess


def stop_program(process: subprocess.Popen[bytes]) -> None:
    """Kill the process group of `process`, started in a session of its own.

    Windows has no process groups: the process alone is ended.
    """
    if sys.platform == "win32":
        process.kill()
        return
    # macOS answers EPERM, not ESRCH, for a group with nothing but the dead in it
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)
