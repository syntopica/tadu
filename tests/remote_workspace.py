from pathlib import Path

from build_pushed_repo import build_pushed_repo
from copy_repo import copy_repo
from ready_template import ready_template


def remote_workspace(directory: Path, folder: str = "") -> tuple[Path, Path]:
    """A bare remote and a clone whose workspace file is pushed in `folder` ("" or `name/`)."""
    file = f"{folder}tadu-workspace.toml"
    template = ready_template(build_pushed_repo, file, "version = 1\n", "Workspace")
    return copy_repo(template, directory)
