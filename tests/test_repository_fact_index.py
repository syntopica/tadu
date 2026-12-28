from pathlib import Path

import pytest
from git_repo import git_repo
from with_slashes import with_slashes
from write_files import write_files

from tadu.repository_fact_index import repository_fact_index


def test_it_indexes_and_prints_the_warnings(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path)
    write_files(root, {"x/tadu-facts.json": '{"bad": 1}'})
    assert repository_fact_index(root).facts == {}
    assert "x/tadu-facts.json" in with_slashes(capsys.readouterr().err)
