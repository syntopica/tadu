from pathlib import Path

from build_remote_repo import build_remote_repo
from git_repo import commit, git


def build_pushed_repo(directory: Path, path: str, text: str, message: str) -> None:
    """A `build_remote_repo` with one more pushed commit that writes `text` to `path`."""
    build_remote_repo(directory)
    clone = directory / "clone"
    commit(clone, {path: text}, message)
    git(clone, "push", "-q", "origin", "main")
