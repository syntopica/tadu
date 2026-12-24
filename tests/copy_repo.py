"""Copy a ready repository."""

import shutil
from pathlib import Path

from git_repo import git


def copy_repo(template: Path, directory: Path) -> tuple[Path, Path]:
    """Copy the template's bare remote and clone into `directory`, the clone pointing there."""
    bare, clone = directory / "remote.git", directory / "clone"
    shutil.copytree(template / "remote.git", bare)
    shutil.copytree(template / "clone", clone)
    config = clone / ".git" / "config"
    config.write_text(config.read_text().replace(str(template / "remote.git"), str(bare)))
    # The index holds the template's file identities; without this the next `status` rewrites it.
    git(clone, "update-index", "-q", "--refresh")
    return bare, clone
