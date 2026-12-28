import json
from datetime import date
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from with_slashes import with_slashes

from tadu.roots_fact_findings import roots_fact_findings

TODAY = date(2026, 12, 12)


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("roots"))
    files = {"facts/tadu-facts.json": json.dumps({**MANIFEST, "bogus": 1}), "sub/a.txt": "a"}
    commit(root, files, "facts")
    return root


def test_once_per_checkout_with_root_relative_paths(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(repo)
    found = roots_fact_findings((".", "sub"), TODAY)
    assert [(f.code, with_slashes(f.path)) for f in found] == [("K001", "facts/tadu-facts.json")]


def test_a_root_outside_git_or_missing_has_none(tmp_path: Path) -> None:
    assert roots_fact_findings((str(tmp_path), str(tmp_path / "gone")), TODAY) == []
