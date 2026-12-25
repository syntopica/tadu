from pathlib import Path

from git_repo import git_repo

from tadu.git_ignores import git_ignores


def test_an_ignored_path(tmp_path: Path) -> None:
    assert not git_ignores(tmp_path, ".tadu/open/t-1.json")
    root = git_repo(tmp_path / "shop")
    (root / ".gitignore").write_text("/*\n!/todo/\n")
    assert git_ignores(root, ".tadu/open/t-1.json")
    assert not git_ignores(root, "todo/open/t-1.json")
