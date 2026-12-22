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


def test_an_added_environment_turns_replacements_off(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    old = commit(root, {"a.txt": "old\n"}, "old")
    new = commit(root, {"a.txt": "new\n"}, "new")
    git(root, "replace", old, new)
    with GitObjectReader(root, env={"GIT_NO_REPLACE_OBJECTS": "1"}) as reader:
        found = reader.read(f"{old}:a.txt")
    assert found is not None
    assert found[1] == b"old\n"
