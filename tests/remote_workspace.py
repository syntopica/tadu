from pathlib import Path

from git_repo import commit, git
from remote_repo import remote_repo


def remote_workspace(directory: Path, folder: str = "") -> tuple[Path, Path]:
    """A bare remote and a clone whose workspace file is pushed in `folder` ("" or `name/`)."""
    bare, clone = remote_repo(directory)
    commit(clone, {f"{folder}tadu-workspace.toml": "version = 1\n"}, "Workspace")
    git(clone, "push", "-q", "origin", "main")
    return bare, clone
