"""The history of an item does not depend on line ends, git's settings or the environment."""

import json
from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main

ID = sample_id(1)
TWO_LINES = f"# TODO\n\n- [ ] Ship the importer.\n  It reads both files.\n\n  ID: {ID}\n"


def subjects(root: Path, capsys: pytest.CaptureFixture[str]) -> list[str]:
    assert main(["show", ID, str(root), "--history", "--json"]) == 0
    shown = json.loads(capsys.readouterr().out)
    return [entry["subject"] for entry in shown["history"]]


def changes(capsys: pytest.CaptureFixture[str], *args: str) -> list[dict[str, str]]:
    capsys.readouterr()
    assert main(["changes", *args, "--until", "2030-01-01", "--json"]) == 0
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def two_versions(root: Path, end: str = "\n") -> Path:
    git_repo(root)
    git(root, "config", "core.autocrlf", "false")
    (root / "TODO.md").write_bytes(TWO_LINES.replace("\n", end).encode())
    commit(root, {}, "Add")
    text = TWO_LINES.replace("both files", "every file")
    (root / "TODO.md").write_bytes(text.replace("\n", end).encode())
    commit(root, {}, "Reword")
    return root


@pytest.mark.parametrize("end", ["\n", "\r\n"], ids=["LF", "CRLF"])
def test_a_multi_line_item(tmp_path: Path, capsys: pytest.CaptureFixture[str], end: str) -> None:
    root = two_versions(tmp_path, end)
    assert subjects(root, capsys) == ["Reword", "Add"]


def test_a_file_that_changed_its_line_ends(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = two_versions(tmp_path)
    (root / "TODO.md").write_bytes((root / "TODO.md").read_bytes().replace(b"\n", b"\r\n"))
    commit(root, {}, "Change the line ends")
    assert subjects(root, capsys) == ["Reword", "Add"]


def test_a_textconv_driver(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = two_versions(tmp_path)
    git(root, "config", "diff.up.textconv", "tr a-z A-Z <")
    commit(root, {".gitattributes": "TODO.md diff=up\n"}, "Add a driver")
    assert subjects(root, capsys) == ["Reword", "Add"]


def test_a_task_reopened_from_the_archive(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = {"tadu": 2, "categories": {"core": "Core"}, "archive": {"after_days": 1}}
    root = task_backlog(git_repo(tmp_path), [sample_task(1)], config)
    commit(root, {}, "Add")
    close = ["close", str(root), "--id", ID, "--evidence", "ok", "--date", "2026-01-05"]
    assert main([*close, "--write"]) == 0
    commit(root, {}, "Close")
    assert main(["archive", str(root), "--write"]) == 0
    commit(root, {}, "Archive")
    assert main(["reopen", ID, "--reason", "Broken.", "--root", str(root), "--write"]) == 0
    commit(root, {}, "Reopen")
    capsys.readouterr()
    assert subjects(root, capsys) == ["Reopen", "Archive", "Close", "Add"]


@pytest.mark.parametrize("since", ["1969-01-01", "1970-01-01", "1970-01-05", "2000-01-01"])
def test_changes_since_the_beginning(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], since: str
) -> None:
    root = two_versions(tmp_path)
    assert len(changes(capsys, str(root), "--since", since)) == 2


def test_relative_paths_in_diffs(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = git_repo(tmp_path)
    commit(root, {"app/TODO.md": TWO_LINES}, "Add")
    assert main(["migrate", str(root / "app"), "--write"]) == 0
    commit(root, {}, "Migrate")
    asked = (str(root / "app"), "--since", "2000-01-01")
    before = [entry["event"] for entry in changes(capsys, *asked)]
    git(root, "config", "diff.relative", "true")
    assert [entry["event"] for entry in changes(capsys, *asked)] == before
    assert before == ["migrated", "created"]


def test_a_hook_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here, there = two_versions(tmp_path / "here"), git_repo(tmp_path / "there")
    commit(there, {"TODO.md": "- [ ] Another item.\n"}, "Other")
    monkeypatch.setenv("GIT_DIR", str(there / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(there))
    assert subjects(here, capsys) == ["Reword", "Add"]
