from pathlib import Path

import pytest
from git_repo import git, git_repo
from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main


def test_a_dry_run_then_the_move(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    (root / "TODO_HISTORY_INDEX.jsonl").write_text("")
    assert main(["migrate", str(root)]) == 0
    assert capsys.readouterr().out == (
        "tadu migrate: would move todo to .tadu\n"
        "tadu migrate: would move TODO_HISTORY_INDEX.jsonl to .tadu/history-index.jsonl\n"
        "tadu migrate: dry run: add --write\n"
    )
    assert not (root / ".tadu").exists()
    assert main(["migrate", str(root), "--write"]) == 0
    assert "commit the old and the new paths together" in capsys.readouterr().out
    assert (root / ".tadu" / "history-index.jsonl").is_file()
    assert sorted(path.name for path in root.iterdir()) == [".tadu"]


def test_the_two_folders_become_one(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(
        legacy_backlog(tmp_path, [sample_task(1), sample_task(2)]), [sample_task(1)]
    )
    assert main(["migrate", str(root), "--write"]) == 0
    assert "remove 2 copies of what .tadu/ already holds" in capsys.readouterr().out
    assert not (root / "todo").exists()
    assert main(["list", str(root)]) == 0


def test_a_conflict_moves_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(
        legacy_backlog(tmp_path, [sample_task(1, title="Other"), sample_task(2)]), [sample_task(1)]
    )
    assert main(["migrate", str(root), "--write"]) == 2
    assert "differ; keep one of them" in capsys.readouterr().err
    assert len([*(root / "todo").rglob("t-*.json")]) == 2


def test_a_refusal_moves_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = legacy_backlog(git_repo(tmp_path), [sample_task(1)])
    (root / ".gitignore").write_text("/*\n!/todo/\n")
    assert main(["migrate", str(root), "--write"]) == 2
    assert "make .gitignore treat both alike first" in capsys.readouterr().err
    assert (root / "todo" / "tadu.json").is_file()
    assert git(root, "status", "--porcelain") == "?? todo/\n"


def test_markdown_beside_the_old_folder_is_brought_in_too(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    (root / "TODO.md").write_text("# TODO\n\n## Core\n\n- [ ] Written by hand since.\n")
    assert main(["migrate", str(root), "--write"]) == 0
    assert not (root / "TODO.md").exists()
    assert len([*(root / ".tadu").rglob("t-*.json")]) == 2
