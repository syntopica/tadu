"""A second clone of the workspace, which nobody pulls again."""

import json
import os
from dataclasses import replace
from pathlib import Path

from config_home_variable import CONFIG_HOME
from git_repo import git
from source_checkouts import SourceWorkspace


def stale_clone(work: SourceWorkspace, directory: Path) -> SourceWorkspace:
    """A clone taken now, with this machine's paths, listed in `auto` instead of `work.root`."""
    stale = directory / "stale"
    git(directory, "clone", "-q", git(work.root, "remote", "get-url", "origin").strip(), str(stale))
    local = "tadu-workspace.local.toml"
    (stale / local).write_text((work.root / local).read_text())
    config = Path(os.environ[CONFIG_HOME]) / "tadu" / "config.toml"
    old, new = json.dumps(str(work.root)), json.dumps(str(stale))
    config.write_text(config.read_text().replace(old, new))
    return replace(work, root=stale)
