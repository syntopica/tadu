"""Set up what the source commands need."""

import json
import os
from pathlib import Path

from fake_provider import fake_provider
from git_repo import commit, git
from remote_repo import remote_repo
from source_checkouts import SourceWorkspace

WORKSPACE = 'version = 1\n[[repository]]\nkey = "shop"\n[[repository]]\nkey = "blog"\n'
BACKLOG = {"todo/tadu.json": json.dumps({"tadu": 2, "categories": {"sales": "Sales"}})}


def source_workspace(
    tmp_path: Path, items: dict[str, dict[str, object]], *, auto: bool = True
) -> SourceWorkspace:
    """A workspace clone and repositories `shop` and `blog`, each with its bare remote.

    The user's config names the fake provider `mail`, which answers with `items`.
    """
    _, root = remote_repo(tmp_path / "workspace")
    commit(root, {"tadu-workspace.toml": WORKSPACE}, "Workspace")
    git(root, "push", "-q", "origin", "main")
    repositories: dict[str, Path] = {}
    for key in ("shop", "blog"):
        _, clone = remote_repo(tmp_path / key)
        commit(clone, BACKLOG, "Backlog")
        git(clone, "push", "-q", "origin", "main")
        repositories[key] = clone
    paths = "".join(f"{key} = {json.dumps(str(path))}\n" for key, path in repositories.items())
    (root / "tadu-workspace.local.toml").write_text(f"version = 1\n[paths]\n{paths}")
    provider = tmp_path / "provider"
    provider.mkdir()
    command = json.dumps(fake_provider(provider, items))
    allowed = json.dumps([str(root)] if auto else [])
    config = Path(os.environ["XDG_CONFIG_HOME"]) / "tadu" / "config.toml"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(f"version = 1\n[providers.mail]\ncommand = {command}\nauto = {allowed}\n")
    return SourceWorkspace(root, repositories, provider)
