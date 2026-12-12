from pathlib import Path

from git_repo import commit, git, git_repo

from tadu.history_unavailable import history_unavailable


def test_unborn_shallow_and_ordinary_history(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "full")
    assert history_unavailable(root)
    commit(root, {"a": "1"}, "one")
    commit(root, {"a": "2"}, "two")
    assert not history_unavailable(root)
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth", "1", f"file://{root}", str(clone))
    assert history_unavailable(clone)
