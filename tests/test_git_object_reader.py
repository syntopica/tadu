from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from partial_clone import partial_clone
from remote_repo import remote_repo

from tadu.git_object_reader import GitObjectReader
from tadu.history_error import HistoryError


def test_reads_blobs_and_trees_and_none_when_absent(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    sha = commit(root, {"d/a.txt": "hello\n"}, "one")
    with GitObjectReader(root) as reader:
        found = reader.read(f"{sha}:./d/a.txt")
        assert found == (git(root, "rev-parse", f"{sha}:d/a.txt").strip(), b"hello\n")
        tree = reader.read(f"{sha}:./d")
        assert tree is not None
        assert b"a.txt" in tree[1]
        assert reader.read(f"{sha}:./nothing") is None
        assert reader.read(f"{sha}:./d/a.txt") == found


def test_a_fetched_commit_is_read_without_replacements(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    old = commit(root, {"a.txt": "old\n"}, "old")
    new = commit(root, {"a.txt": "new\n"}, "new")
    git(root, "replace", old, new)
    with GitObjectReader(root, fetched=True) as reader:
        found = reader.read(f"{old}:a.txt")
    assert found is not None
    assert found[1] == b"old\n"


def test_a_partial_clone_fetches_what_it_lacks(tmp_path: Path) -> None:
    clone = partial_clone(remote_repo(tmp_path)[0], tmp_path / "partial")
    with GitObjectReader(clone, fetched=True) as reader:
        found = reader.read("HEAD:README.md")
        assert reader.read("HEAD:gone.md") is None
    assert found is not None
    assert found[1] == b"shop\n"


def test_a_file_that_cannot_be_fetched_never_reads_as_absent(tmp_path: Path) -> None:
    remote, _ = remote_repo(tmp_path)
    clone = partial_clone(remote, tmp_path / "partial")
    remote.rename(tmp_path / "gone")
    with (
        GitObjectReader(clone, fetched=True) as reader,
        pytest.raises(HistoryError, match=r"git does not have HEAD:README\.md"),
    ):
        reader.read("HEAD:README.md")


def test_an_object_still_missing_after_the_fetch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("tadu.git_object_reader.fetch_missing_object", lambda *_: True)
    with (
        GitObjectReader(git_repo(tmp_path), fetched=True) as reader,
        pytest.raises(HistoryError, match="git does not have HEAD:a"),
    ):
        reader.read("HEAD:a")
