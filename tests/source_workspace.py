"""Set up what the source commands need."""

import json
import os
from pathlib import Path

from build_pushed_repo import build_pushed_repo
from config_home_variable import CONFIG_HOME
from copy_repo import copy_repo
from fake_provider import fake_provider
from ready_template import ready_template
from source_checkouts import SourceWorkspace

WORKSPACE = 'version = 1\n[[repository]]\nkey = "shop"\n[[repository]]\nkey = "blog"\n'
BACKLOG = json.dumps({"tadu": 2, "categories": {"sales": "Sales"}})


def source_workspace(
    tmp_path: Path, items: dict[str, dict[str, object]], *, auto: bool = True
) -> SourceWorkspace:
    """A workspace clone and repositories `shop` and `blog`, each with its bare remote.

    The user's config names the fake provider `mail`, which answers with `items`.
    """
    workspace = ready_template(build_pushed_repo, "tadu-workspace.toml", WORKSPACE, "Workspace")
    _, root = copy_repo(workspace, tmp_path / "workspace")
    backlog = ready_template(build_pushed_repo, ".tadu/tadu.json", BACKLOG, "Backlog")
    repositories = {key: copy_repo(backlog, tmp_path / key)[1] for key in ("shop", "blog")}
    paths = "".join(f"{key} = {json.dumps(str(path))}\n" for key, path in repositories.items())
    (root / "tadu-workspace.local.toml").write_text(f"version = 1\n[paths]\n{paths}")
    provider = tmp_path / "provider"
    provider.mkdir()
    command = json.dumps(fake_provider(provider, items))
    allowed = json.dumps([str(root)] if auto else [])
    config = Path(os.environ[CONFIG_HOME]) / "tadu" / "config.toml"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(f"version = 1\n[providers.mail]\ncommand = {command}\nauto = {allowed}\n")
    return SourceWorkspace(root, repositories, provider)
