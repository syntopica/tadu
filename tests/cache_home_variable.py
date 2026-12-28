"""The variable that moves the user's cache directory."""

import sys

# The second is platformdirs' own: on Windows it otherwise asks the system for the folder.
CACHE_HOME = "WIN_PD_OVERRIDE_LOCAL_APPDATA" if sys.platform == "win32" else "XDG_CACHE_HOME"
