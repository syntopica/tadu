"""The bash that runs this repository's scripts."""

import shutil

# By its full path: started by name, Windows finds the bash of WSL before the one of git.
BASH = shutil.which("bash") or "bash"
