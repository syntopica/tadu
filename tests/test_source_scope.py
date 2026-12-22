from argparse import Namespace
from pathlib import Path

from source_workspace import source_workspace

from tadu.source_scope import source_scope


def test_the_remote_workspace_this_machine_and_the_providers(tmp_path: Path) -> None:
    work = source_workspace(tmp_path, {})
    (work.root / "tadu-workspace.toml").write_text("not read\n")
    workspace, tip, local, providers = source_scope(Namespace(workspace=str(work.root)))
    assert [entry.key for entry in workspace.repositories] == ["shop", "blog"]
    assert tip.branch == "main"
    assert local.paths["shop"] == work.repositories["shop"].resolve()
    assert list(providers) == ["mail"]
    assert source_scope(Namespace(workspace=str(work.root), no_config=True))[3] == {}
