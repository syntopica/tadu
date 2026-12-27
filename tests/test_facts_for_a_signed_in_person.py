"""Facts a link leads out of the checkout are not shown to a signed-in person."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from git_repo import commit, git_repo

from tadu.find_fact_manifests import find_fact_manifests
from tadu.read_json_folder import read_json_folder
from tadu.signed_in_login import SIGNED_IN_LOGIN

NAME = "tadu-facts.json"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "private.json").write_text('{"secret": 1}')
    root = git_repo(tmp_path / "shop")
    commit(root, {f"facts/{NAME}": "{}", "facts/open/a.json": "{}"}, "first")
    (root / "linked").mkdir()
    (root / "linked" / NAME).symlink_to(tmp_path / "private.json")
    (root / "facts" / "open" / "b.json").symlink_to(tmp_path / "private.json")
    return root


@pytest.fixture
def signed_in() -> Iterator[None]:
    token = SIGNED_IN_LOGIN.set("ana")
    yield
    SIGNED_IN_LOGIN.reset(token)


def test_on_the_command_line_links_are_read(repo: Path) -> None:
    assert find_fact_manifests(repo) == (repo / "facts" / NAME, repo / "linked" / NAME)
    assert [file.problem for file in read_json_folder(repo / "facts", "open")] == [None, None]


@pytest.mark.usefixtures("signed_in")
def test_a_signed_in_person_sees_only_what_is_in_the_checkout(repo: Path) -> None:
    assert find_fact_manifests(repo) == (repo / "facts" / NAME,)
    kept, linked = read_json_folder(repo / "facts", "open")
    assert (kept.problem, linked.data) == (None, None)
    assert linked.problem == "not shown: a symbolic link leads it out of the collection"
