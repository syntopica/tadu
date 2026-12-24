from pathlib import Path

import pytest
from git_repo import git
from partial_clone import partial_clone
from remote_repo import remote_repo

from tadu.fetch_missing_object import fetch_missing_object
from tadu.history_error import HistoryError


@pytest.fixture
def places(tmp_path: Path) -> tuple[Path, Path, str]:
    """The remote, a partial clone of it, and the commit both have."""
    remote, _ = remote_repo(tmp_path)
    clone = partial_clone(remote, tmp_path / "partial")
    return remote, clone, git(clone, "rev-parse", "HEAD").strip()


def test_what_the_remote_has_is_fetched(places: tuple[Path, Path, str]) -> None:
    remote, clone, commit = places
    assert fetch_missing_object(clone, f"{commit}:README.md")
    remote.rename(remote.with_name("gone"))
    assert git(clone, "show", f"{commit}:README.md") == "shop\n"


def test_a_path_the_commit_lacks(places: tuple[Path, Path, str]) -> None:
    _, clone, commit = places
    (clone / "new.md").write_text("only on disk\n", encoding="utf-8")
    assert not fetch_missing_object(clone, f"{commit}:gone.md")
    assert not fetch_missing_object(clone, f"{commit}:new.md")


def test_an_unreachable_remote_is_not_an_absent_file(places: tuple[Path, Path, str]) -> None:
    remote, clone, commit = places
    remote.rename(remote.with_name("gone"))
    with pytest.raises(HistoryError) as caught:
        fetch_missing_object(clone, f"{commit}:README.md")
    assert str(caught.value) == f"git does not have {commit}:README.md and could not fetch it"
