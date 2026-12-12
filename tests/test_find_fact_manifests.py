from pathlib import Path

import pytest
from git_repo import commit, git_repo
from write_files import write_files

from tadu.find_fact_manifests import find_fact_manifests

NAME = "tadu-facts.json"


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("find"))
    commit(
        root,
        {
            f"committed/{NAME}": "{}",
            f"my dir/ñ/{NAME}": "{}",
            f"gone/{NAME}": "{}",
            f"other/{NAME}.bak": "{}",
            ".gitignore": "ignored/\n",
        },
        "first",
    )
    write_files(root, {f"untracked/{NAME}": "{}", f"ignored/{NAME}": "{}"})
    (root / "gone" / NAME).unlink()
    return root


def test_committed_untracked_and_unicode_manifests_are_found(repo: Path) -> None:
    found = find_fact_manifests(repo)
    names = [p.relative_to(repo).as_posix() for p in found]
    assert names == [f"committed/{NAME}", f"my dir/ñ/{NAME}", f"untracked/{NAME}"]


def test_no_git_no_collections(tmp_path: Path) -> None:
    assert find_fact_manifests(tmp_path) == ()
