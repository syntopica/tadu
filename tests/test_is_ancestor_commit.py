from pathlib import Path

from git_repo import commit, git_repo

from tadu.is_ancestor_commit import is_ancestor_commit


def test_only_a_known_earlier_commit_is_an_ancestor(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    old = commit(root, {"a.md": "a"}, "One")
    new = commit(root, {"a.md": "b"}, "Two")
    assert is_ancestor_commit(root, old, new)
    assert not is_ancestor_commit(root, new, old)
    assert not is_ancestor_commit(root, "1" * 40, new)
    assert not is_ancestor_commit(root, "--all", new)
