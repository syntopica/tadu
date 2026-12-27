from pathlib import Path

import pytest

from tadu.cli import main
from tadu.load_local_config import load_local_config
from tadu.load_workspace import load_workspace
from tadu.lone_backlog import lone_backlog
from tadu.repository_entry import RepositoryEntry
from tadu.workspace_error import WorkspaceError


def shop(tmp_path: Path) -> Path:
    root = tmp_path / "shop"
    root.mkdir()
    (root / "TODO.md").write_text("# TODO\n\n## Active\n\n- [ ] **Fix the login**\n")
    return root


def test_a_repository_is_a_workspace_of_itself(tmp_path: Path) -> None:
    root = shop(tmp_path)
    assert lone_backlog(root)
    loaded = load_workspace(root)
    assert loaded.repositories == (RepositoryEntry("shop", None),)
    assert load_local_config(root, loaded).paths == {"shop": root.resolve()}


def test_a_workspace_file_wins(tmp_path: Path) -> None:
    root = shop(tmp_path)
    (root / "tadu-workspace.toml").write_text("version = 1\n")
    assert not lone_backlog(root)
    loaded = load_workspace(root)
    assert loaded.repositories == ()
    assert load_local_config(root, loaded).paths == {}


def test_neither_says_how_to_start(tmp_path: Path) -> None:
    assert not lone_backlog(tmp_path)
    with pytest.raises(
        WorkspaceError, match=r"no tadu-workspace\.toml and no backlog; `tadu init`"
    ):
        load_workspace(tmp_path)


def test_a_command_takes_it_as_its_workspace(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["list", "--workspace", str(shop(tmp_path))]) == 0
    assert "Fix the login" in capsys.readouterr().out
