import json
from pathlib import Path

import pytest
from fact_dir import claimed_fact_file, fact_dir

from tadu.cli import main


def test_set_changes_a_claimed_fact(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    argv = ["fact", "set", path.stem, "title=New", "value=2026-05-01", 'notes=["a", "b"]']
    assert main([*argv, "--dir", str(directory), "--write"]) == 0
    fact = json.loads(path.read_text())
    assert (fact["title"], fact["value"], fact["notes"]) == ("New", "2026-05-01", ["a", "b"])


def test_a_dry_run_changes_nothing(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_text()
    assert main(["fact", "set", path.stem, "title=New", "--dir", str(directory)]) == 0
    assert path.read_text() == before


def test_state_cannot_be_set(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_text()
    argv = ["fact", "set", path.stem, "state=verified", "--dir", str(directory), "--write"]
    assert main(argv) == 1
    assert "state: cannot be set" in capsys.readouterr().err
    assert path.read_text() == before


def test_a_bad_value_is_exit_one(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    assert main(["fact", "set", path.stem, "value=soon", "--dir", str(directory)]) == 1
    assert "value: date must be" in capsys.readouterr().err


def test_a_word_without_equals_is_exit_two(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    assert main(["fact", "set", path.stem, "title", "--dir", str(directory)]) == 2
    assert "is not key=value" in capsys.readouterr().err
