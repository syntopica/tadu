"""A backlog still in todo/ works as before, and its history goes on after the move."""

import json
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from legacy_backlog import legacy_backlog
from sample_task import sample_id, sample_task

from tadu.cli import main
from tadu.remote_task_files import remote_task_files
from tadu.remote_tip import RemoteTip

ONE = f"{sample_id(1)}.json"


def test_commands_read_and_write_the_old_folder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = legacy_backlog(tmp_path, [sample_task(1)])
    where = [str(root)]
    assert main(["add", *where, "--title", "Two", "--category", "core", "--write"]) == 0
    assert main(["close", *where, "--id", sample_id(1), "--evidence", "ok", "--write"]) == 0
    assert (root / "todo" / "closed" / ONE).is_file()
    assert len([*(root / "todo" / "open").glob("t-*.json")]) == 1
    assert not (root / ".tadu").exists()
    capsys.readouterr()
    assert main(["doctor", str(root)]) == 0
    assert "C008" in capsys.readouterr().out


def test_history_and_changes_go_on_across_the_move(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = legacy_backlog(git_repo(tmp_path), [sample_task(1)])
    commit(root, {}, "Add")
    assert main(["migrate", str(root), "--write"]) == 0
    commit(root, {}, "Move the backlog")
    where = [str(root)]
    assert main(["close", *where, "--id", sample_id(1), "--evidence", "ok", "--write"]) == 0
    commit(root, {}, "Close")
    capsys.readouterr()
    days = ["--since", "2026-11-01", "--until", "2026-11-30"]
    assert main(["changes", str(root), *days, "--json"]) == 0
    entries = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [(entry["event"], entry["subject"]) for entry in entries] == [
        ("closed", "Close"),
        ("created", "Add"),
    ]
    assert main(["show", sample_id(1), str(root), "--history"]) == 0
    out = capsys.readouterr().out
    assert "Add" in out
    assert "Move the backlog" not in out


def test_a_remote_that_has_not_moved_yet(tmp_path: Path) -> None:
    root = legacy_backlog(git_repo(tmp_path), [sample_task(1)])
    tip = RemoteTip(root, "main", commit(root, {}, "Add"), "")
    assert remote_task_files(tip, ".") == {sample_id(1): (f"todo//open/{ONE}",)}
