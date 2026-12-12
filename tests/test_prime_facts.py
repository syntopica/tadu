import shutil
from pathlib import Path

import pytest
from golden_fact_collection import FACT_ID  # noqa: F401
from golden_fact_only_repo import fact_only_repo

from tadu.cli import main


def test_prime_prints_one_fact_line_after_the_briefing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = fact_only_repo(tmp_path / "repo")
    monkeypatch.chdir(repo)
    assert main(["prime", "."]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[-1].startswith("Facts facts (facts): 1 current, 0 retracted, ")
    assert sum(line.startswith("Facts ") for line in lines) == 1


def test_prime_without_a_collection_is_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = fact_only_repo(tmp_path / "repo")
    shutil.rmtree(repo / "facts")
    monkeypatch.chdir(repo)
    assert main(["prime", "."]) == 0
    assert "Facts " not in capsys.readouterr().out
