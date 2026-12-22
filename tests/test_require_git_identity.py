from pathlib import Path

import pytest
from git_repo import git, git_repo

from tadu.history_error import HistoryError
from tadu.require_git_identity import require_git_identity


def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository where git takes an identity from the environment or nowhere."""
    monkeypatch.delenv("EMAIL", raising=False)
    root = git_repo(tmp_path / "repo")
    git(root, "config", "user.useConfigOnly", "true")
    return root


@pytest.mark.parametrize("given", ["AUTHOR", "COMMITTER"])
def test_one_identity_is_not_enough(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, given: str
) -> None:
    root = checkout(tmp_path, monkeypatch)
    monkeypatch.setenv(f"GIT_{given}_NAME", "Ana")
    monkeypatch.setenv(f"GIT_{given}_EMAIL", "ana@example.com")
    with pytest.raises(HistoryError, match="no git identity"):
        require_git_identity(root)


def test_both(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = checkout(tmp_path, monkeypatch)
    git(root, "config", "user.name", "Ana")
    git(root, "config", "user.email", "ana@example.com")
    require_git_identity(root)
