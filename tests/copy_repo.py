"""Copy a ready repository."""

import re
import shutil
from pathlib import Path

from git_repo import git


def copy_repo(template: Path, directory: Path) -> tuple[Path, Path]:
    """Copy the template's bare remote and clone into `directory`, the clone pointing there."""
    bare, clone = directory / "remote.git", directory / "clone"
    shutil.copytree(template / "remote.git", bare)
    shutil.copytree(template / "clone", clone)
    config = clone / ".git" / "config"
    # The whole line: on Windows git writes the path with each backslash doubled.
    url = f"url = {bare.as_posix()}"
    config.write_text(re.sub(r"url = .*", lambda _: url, config.read_text()))
    # The index holds the template's file identities; without this the next `status` rewrites it.
    git(clone, "update-index", "-q", "--refresh")
    return bare, clone
