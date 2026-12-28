"""The variable `~` is read from."""

import sys

HOME = "USERPROFILE" if sys.platform == "win32" else "HOME"
