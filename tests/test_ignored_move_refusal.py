from pathlib import Path

import pytest
from git_repo import git_repo
from legacy_backlog import legacy_backlog

from tadu.cli import main
from tadu.ignored_move_refusal import ignored_move_refusal
from tadu.plan_backlog_move import plan_backlog_move


def test_a_file_only_one_place_ignores(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = legacy_backlog(git_repo(tmp_path), [])
    (root / "todo" / "private.txt").write_text("mine\n")
    (root / ".gitignore").write_text("todo/private.txt\n")
    refusal = ignored_move_refusal(root, plan_backlog_move(root)) or ""
    assert refusal.startswith("git ignores only one of todo/private.txt and .tadu/private.txt;")
    assert main(["migrate", str(root), "--write"]) == 2
    assert "todo/private.txt" in capsys.readouterr().err
    assert (root / "todo" / "private.txt").exists()


def test_files_both_places_treat_alike(tmp_path: Path) -> None:
    root = legacy_backlog(git_repo(tmp_path), [])
    (root / "todo" / ".DS_Store").write_text("x")
    (root / ".gitignore").write_text(".DS_Store\n")
    assert ignored_move_refusal(root, plan_backlog_move(root)) is None


def test_many_files_are_counted(tmp_path: Path) -> None:
    root = legacy_backlog(git_repo(tmp_path), [])
    for number in range(5):
        (root / "todo" / f"{number}.txt").write_text("x")
    (root / ".gitignore").write_text("todo/*.txt\n")
    assert " and 2 more;" in (ignored_move_refusal(root, plan_backlog_move(root)) or "")
