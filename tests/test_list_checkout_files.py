from pathlib import Path

from git_repo import commit, git_repo
from write_files import write_files

from tadu.list_checkout_files import list_checkout_files


def test_tracked_untracked_and_deleted_files_but_not_ignored(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"a.md": "a", "gone.md": "g", ".gitignore": "skip/\n"}, "first")
    write_files(root, {"new/b.md": "b", "skip/c.md": "c"})
    assert sorted(list_checkout_files(root)) == [".gitignore", "a.md", "gone.md", "new/b.md"]


def test_outside_git(tmp_path: Path) -> None:
    assert list_checkout_files(tmp_path) == ()


def test_only_what_a_pathspec_matches(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"a.md": "a", "b.txt": "b", "in/a.md": "a"}, "first")
    assert sorted(list_checkout_files(root, ":(glob)**/a.md")) == ["a.md", "in/a.md"]
