from pathlib import Path

import pytest
from git_repo import commit, git
from remote_repo import remote_repo

from tadu.fetched_workspace import fetched_workspace
from tadu.workspace_error import WorkspaceError


def workspace_text(remote: str, backlog: str, branch: str) -> str:
    return (
        'version = 1\n\n[[repository]]\nkey = "shop"\n'
        f'remote = "{remote}"\nbacklog = "{backlog}"\nbranch = "{branch}"\n'
    )


def test_the_workspace_file_is_the_remotes(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    old = workspace_text("https://host/shop/old", ".", "main")
    commit(clone, {"team/tadu-workspace.toml": old}, "Old")
    git(clone, "push", "-q", "origin", "main")
    git(tmp_path, "clone", "-q", str(bare), "other")
    other = tmp_path / "other"
    new = workspace_text("https://host/shop/new", "docs", "next")
    sha = commit(other, {"team/tadu-workspace.toml": new}, "New")
    git(other, "push", "-q", "origin", "main")
    workspace, tip = fetched_workspace(clone / "team")
    assert workspace.root == clone / "team"
    assert (tip.commit, tip.place) == (sha, "team/")
    [shop] = workspace.repositories
    assert (shop.remote, shop.backlog, shop.branch) == ("https://host/shop/new", "docs", "next")


@pytest.mark.parametrize(
    ("content", "reason"),
    [(None, "not on origin/main"), ("version = ", "tadu-workspace.toml"), ("version = 2", "1")],
)
def test_a_missing_or_broken_file(tmp_path: Path, content: str | None, reason: str) -> None:
    _, clone = remote_repo(tmp_path)
    if content:
        commit(clone, {"tadu-workspace.toml": content}, "Broken")
        git(clone, "push", "-q", "origin", "main")
    # only the local file is good: it must not be read
    (clone / "tadu-workspace.toml").write_text("version = 1\n")
    with pytest.raises(WorkspaceError, match=reason):
        fetched_workspace(clone)
