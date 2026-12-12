from pathlib import Path

from git_repo import commit, git, git_repo

from tadu.git_object_reader import GitObjectReader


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
