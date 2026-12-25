from pathlib import Path

import pytest
from legacy_backlog import legacy_backlog
from task_backlog import task_backlog

from tadu.cli import main
from tadu.taken_folder_refusal import taken_folder_refusal


def test_a_free_place(tmp_path: Path) -> None:
    assert taken_folder_refusal(tmp_path) is None
    (tmp_path / ".tadu").mkdir()
    assert taken_folder_refusal(tmp_path) is None
    assert taken_folder_refusal(task_backlog(tmp_path / "new", [])) is None


def test_a_place_something_else_has(tmp_path: Path) -> None:
    (tmp_path / ".tadu").write_text("mine\n")
    assert taken_folder_refusal(tmp_path) == ".tadu/ already exists; move it away first"
    folder = tmp_path / "shop" / ".tadu"
    folder.mkdir(parents=True)
    (folder / "notes.md").write_text("mine\n")
    assert taken_folder_refusal(folder.parent) == ".tadu/ already exists; move it away first"


def test_a_linked_folder(tmp_path: Path) -> None:
    real = legacy_backlog(tmp_path / "real", [])
    root = tmp_path / "linked"
    root.mkdir()
    (root / "todo").symlink_to(real / "todo")
    assert (taken_folder_refusal(root) or "").startswith("todo is a symbolic link")


def test_a_link_inside_the_backlog(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path / "shop", [])
    (tmp_path / "elsewhere").mkdir()
    (root / "todo" / "archive").symlink_to(tmp_path / "elsewhere")
    assert (taken_folder_refusal(root) or "").startswith("todo/archive is a symbolic link")


def test_migrate_keeps_the_markdown_backlog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / ".tadu").mkdir()
    (tmp_path / ".tadu" / "notes.md").write_text("mine\n")
    (tmp_path / "TODO.md").write_text("- [ ] x\n")
    assert main(["migrate", str(tmp_path), "--write"]) == 2
    assert ".tadu/ already exists; move it away first" in capsys.readouterr().err
    assert (tmp_path / "TODO.md").exists()
