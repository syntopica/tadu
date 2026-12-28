from pathlib import Path

import pytest
from git_repo import commit, git
from remote_repo import remote_repo

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.run_remote_git import run_remote_git


def pushed_elsewhere(bare: Path, directory: Path, branch: str) -> str:
    git(directory, "clone", "-q", str(bare), "other")
    other = directory / "other"
    sha = commit(other, {"new.md": "new\n"}, "Elsewhere")
    git(other, "push", "-q", "origin", f"HEAD:{branch}")
    return sha


def state(clone: Path) -> tuple[str, str, bytes, bytes, str, bool]:
    return (
        git(clone, "rev-parse", "HEAD"),
        git(clone, "status", "--porcelain"),
        (clone / ".git" / "index").read_bytes(),
        (clone / ".git" / "config").read_bytes(),
        git(clone, "for-each-ref", "refs/heads", "refs/tags"),
        (clone / ".git" / "FETCH_HEAD").exists(),
    )


def test_the_tip_is_the_remotes_and_not_the_checkouts(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    sha = pushed_elsewhere(bare, tmp_path, "main")
    git(tmp_path / "other", "tag", "v1")
    git(tmp_path / "other", "push", "-q", "origin", "v1")
    # a mirroring refspec must not move local branches
    git(clone, "config", "remote.origin.fetch", "+refs/heads/*:refs/heads/mirror/*")
    (clone / "sub").mkdir()
    before = state(clone)
    tip = fetch_remote_tip(clone / "sub")
    assert (tip.root, tip.branch, tip.commit, tip.place) == (clone.resolve(), "main", sha, "sub/")
    assert state(clone) == before


def test_a_changed_default_branch_is_followed(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    sha = pushed_elsewhere(bare, tmp_path, "next")
    git(bare, "symbolic-ref", "HEAD", "refs/heads/next")
    tip = fetch_remote_tip(clone)
    assert (tip.branch, tip.commit) == ("next", sha)


def test_the_branch_of_the_workspace_wins(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    sha = pushed_elsewhere(bare, tmp_path, "release")
    tip = fetch_remote_tip(clone, bare.as_posix(), "release")
    assert (tip.branch, tip.commit) == ("release", sha)
    with pytest.raises(HistoryError, match="could not fetch gone from origin"):
        fetch_remote_tip(clone, branch="gone")


def test_a_fork_is_not_the_remote(tmp_path: Path) -> None:
    _, clone = remote_repo(tmp_path)
    with pytest.raises(HistoryError, match="origin is not the remote the workspace names"):
        fetch_remote_tip(clone, remote="https://example.com/shop/api")


@pytest.mark.parametrize("branch", ["-x", "a:b", "a..b"])
def test_a_branch_name_that_is_not_one(tmp_path: Path, branch: str) -> None:
    _, clone = remote_repo(tmp_path)
    with pytest.raises(HistoryError, match="not a branch name"):
        fetch_remote_tip(clone, branch=branch)


def test_no_origin_and_an_unreachable_one(tmp_path: Path) -> None:
    _, clone = remote_repo(tmp_path)
    git(clone, "remote", "set-url", "origin", str(tmp_path / "token-gone.git"))
    with pytest.raises(HistoryError) as raised:
        fetch_remote_tip(clone)
    assert str(raised.value) == "origin could not be reached"
    git(clone, "remote", "remove", "origin")
    with pytest.raises(HistoryError, match="origin"):
        fetch_remote_tip(clone)


def test_a_failed_fetch_shows_no_address(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _, clone = remote_repo(tmp_path)

    def fail_fetch(root: Path, args: tuple[str, ...]) -> str:
        if args[0] == "fetch":
            msg = "unable to access 'https://ana:secret@example.com/a/b/'"
            raise HistoryError(msg)
        return run_remote_git(root, args)

    monkeypatch.setattr("tadu.fetch_remote_tip.run_remote_git", fail_fetch)
    with pytest.raises(HistoryError) as raised:
        fetch_remote_tip(clone)
    assert str(raised.value) == "could not fetch main from origin"
    assert raised.value.__suppress_context__


def test_a_checkout_that_is_not_on_this_machine(tmp_path: Path) -> None:
    with pytest.raises(HistoryError, match=r"no checkout at .*gone"):
        fetch_remote_tip(tmp_path / "gone")
