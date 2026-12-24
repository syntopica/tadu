from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from partial_clone import partial_clone
from remote_repo import remote_repo

from tadu.history_error import HistoryError
from tadu.run_git import run_git


def test_output_and_standard_input(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "shop")
    assert run_git(root, ("hash-object", "--stdin"), "a\n").strip() == (
        "78981922613b2afb6025042ff6bd878ac1994e85"
    )


def test_failure_names_what_git_said(tmp_path: Path) -> None:
    with pytest.raises(HistoryError) as raised:
        run_git(tmp_path, ("rev-parse", "--show-prefix"))
    assert str(raised.value).startswith("not a git repository")


def test_silent_failure(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "shop")
    commit(root, {"a.md": "a\n"}, "Add a")
    (root / "a.md").write_text("b\n")
    with pytest.raises(HistoryError, match=r"^git diff failed$"):
        run_git(root, ("diff", "--quiet"))


def test_an_added_environment_reaches_git(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "shop")
    env = {"GIT_AUTHOR_NAME": "Zoe", "GIT_AUTHOR_EMAIL": "zoe@example.com"}
    assert run_git(root, ("var", "GIT_AUTHOR_IDENT"), env=env).startswith("Zoe ")


def test_a_warning_is_not_the_reason(tmp_path: Path) -> None:
    clone = partial_clone(remote_repo(tmp_path)[0], tmp_path / "partial")
    blob = git(clone, "rev-parse", "HEAD:README.md").strip()
    with pytest.raises(HistoryError) as raised:
        run_git(clone, ("cat-file", "blob", blob), env={"GIT_NO_LAZY_FETCH": "1"})
    assert "lazy fetching" not in str(raised.value)
    assert blob in str(raised.value)
