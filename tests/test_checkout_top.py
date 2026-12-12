from pathlib import Path

import pytest
from git_repo import commit, git_repo

from tadu.checkout_top import checkout_top


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("top"))
    commit(root, {"sub/a.txt": "a"}, "first")
    return root


def test_top_of_a_subdirectory(repo: Path) -> None:
    top = checkout_top(repo / "sub")
    assert top is not None
    assert top.resolve() == repo.resolve()


def test_none_outside_git(tmp_path: Path) -> None:
    assert checkout_top(tmp_path) is None
