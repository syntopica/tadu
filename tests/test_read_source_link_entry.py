from pathlib import Path

import pytest
from git_repo import commit, git, git_repo

from tadu.git_object_reader import GitObjectReader
from tadu.read_source_link_entry import read_source_link_entry
from tadu.source_link import SourceLink

TEXT = (
    '{"version": 1, "source": "mail:a", "revision": "r1", "tasks": [{"repository": "shop",'
    ' "task": "t-22222222-2222-4222-8222-222222222222",'
    ' "mark": "urn:uuid:11111111-1111-4111-8111-111111111111"}]}'
)


@pytest.fixture(scope="module")
def stored(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, str]:
    root = git_repo(tmp_path_factory.mktemp("entry"))
    commit(root, {"a.json": TEXT}, "Link")
    return root, git(root, "rev-parse", "HEAD:a.json").strip()


def test_a_link_and_an_entry_that_is_none(stored: tuple[Path, str]) -> None:
    root, sha = stored
    with GitObjectReader(root) as reader:
        found = read_source_link_entry(reader, f"100644 blob {sha}\ta.json")
        refused = read_source_link_entry(reader, f"120000 blob {sha}\ta.json")
    assert isinstance(found, SourceLink)
    assert (found.name, found.source) == ("a.json", "mail:a")
    assert refused == "not a regular file"


def test_a_blob_git_does_not_have(stored: tuple[Path, str]) -> None:
    with GitObjectReader(stored[0]) as reader:
        found = read_source_link_entry(reader, f"100644 blob {'0' * 40}\ta.json")
    assert found == "git does not have its content"
