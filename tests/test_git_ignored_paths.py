from pathlib import Path

import pytest
from git_repo import git_repo

from tadu.git_ignored_paths import git_ignored_paths


def test_some_paths(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    (root / ".gitignore").write_text("*.log\n")
    assert git_ignored_paths(root, ["a.log", "b ñ.log", "c.txt"]) == {"a.log", "b ñ.log"}


def test_outside_git_and_without_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert git_ignored_paths(tmp_path, ["a.log"]) == frozenset()
    monkeypatch.setenv("PATH", "")
    assert git_ignored_paths(tmp_path, ["a.log"]) == frozenset()
