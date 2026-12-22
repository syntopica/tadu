from pathlib import Path

from build_remote_repo import build_remote_repo
from copy_repo import copy_repo
from ready_template import ready_template


def remote_repo(directory: Path) -> tuple[Path, Path]:
    """A bare remote and a clone of it with one pushed commit and its own identity."""
    return copy_repo(ready_template(build_remote_repo), directory)
