from pathlib import Path

import pytest
from git_repo import commit, git_repo

from tadu.history_error import HistoryError
from tadu.is_ancestor import is_ancestor


def test_yes_no_and_not_known(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    first = commit(root, {"a": "a\n"}, "First")
    second = commit(root, {"b": "b\n"}, "Second")
    assert is_ancestor(root, first, second)
    assert not is_ancestor(root, second, first)
    with pytest.raises(HistoryError):
        is_ancestor(root, "0" * 40, second)
