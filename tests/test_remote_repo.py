from pathlib import Path

from git_repo import commit, git
from remote_repo import remote_repo


def test_a_copy_shares_nothing_with_the_next(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path / "one")
    commit(clone, {"later.md": "later\n"}, "Later")
    git(clone, "push", "-q", "origin", "main")
    other_bare, other = remote_repo(tmp_path / "two")
    assert git(other, "remote", "get-url", "origin").strip() == other_bare.as_posix()
    assert git(other, "ls-remote", "origin", "main") != git(clone, "ls-remote", "origin", "main")
    assert git(other_bare, "ls-tree", "--name-only", "main") == "README.md\n"
    assert git(bare, "rev-list", "--count", "main") == "2\n"
    stored = b"".join(path.read_bytes() for path in (tmp_path / "two").rglob("*") if path.is_file())
    assert b"tadu-template-" not in stored
