from pathlib import Path

import pytest
from git_repo import git, git_repo

from tadu.check_origin import check_origin
from tadu.history_error import HistoryError

NAMED = "https://host/a/b"
NOT_NAMED = "origin is not the remote the workspace names"


def checkout(directory: Path, url: str, *config: tuple[str, ...]) -> Path:
    root = git_repo(directory)
    git(root, "remote", "add", "origin", url)
    for words in config:
        git(root, "config", *words)
    return root


def test_the_named_remote_written_differently(tmp_path: Path) -> None:
    root = checkout(tmp_path, "git@host:a/b.git")
    check_origin(root, NAMED)
    check_origin(root, None)


@pytest.mark.parametrize(
    ("url", "config", "remote"),
    [
        (NAMED, (), "https://example.com/shop/api"),
        (NAMED, (("url.https://fork/.insteadOf", "https://host/"),), NAMED),
        (NAMED, (("url.https://fork/.pushInsteadOf", "https://host/"),), NAMED),
        (NAMED, (("remote.origin.pushurl", "https://fork/a/b"),), NAMED),
        (NAMED, (("--add", "remote.origin.url", NAMED),), NAMED),
        ("ssh://host:2222/a/b", (), "ssh://host/a/b"),
    ],
)
def test_another_address(
    tmp_path: Path, url: str, config: tuple[tuple[str, ...], ...], remote: str
) -> None:
    root = checkout(tmp_path, url, *config)
    with pytest.raises(HistoryError, match=NOT_NAMED) as raised:
        check_origin(root, remote)
    assert "://" not in str(raised.value)


def test_two_places_when_the_workspace_names_none(tmp_path: Path) -> None:
    root = checkout(tmp_path, NAMED, ("remote.origin.pushurl", "https://fork/a/b"))
    with pytest.raises(HistoryError, match="fetches from and pushes to different places"):
        check_origin(root, None)


def test_no_origin(tmp_path: Path) -> None:
    with pytest.raises(HistoryError, match="origin"):
        check_origin(git_repo(tmp_path), None)
