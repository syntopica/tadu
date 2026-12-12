from pathlib import Path

import pytest
from sample_fact_repo import sample_fact_repo
from sample_fact_tree import C

from tadu.cli import main


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return sample_fact_repo(tmp_path_factory.mktemp("cite"))


def test_a_prefix_prints_the_marker_with_the_full_id(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    assert main(["fact", "cite", "f-bbbbbbbb", "--dir", str(repo)]) == 0
    assert capsys.readouterr().out == f"[[fact:{C}]]\n"


def test_an_ambiguous_prefix_lists_the_candidates(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    assert main(["fact", "cite", "f-aaaaaaaa", "--dir", str(repo)]) == 2
    assert "ambiguous" in capsys.readouterr().err
