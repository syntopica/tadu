import json
from pathlib import Path

import pytest

from tadu.cli import main


def test_init_creates_the_manifest(fact_repo: Path) -> None:
    directory = fact_repo / "facts"
    assert main(["fact", "init", "--dir", str(directory), "--write"]) == 0
    assert json.loads((directory / "tadu-facts.json").read_text()) == {
        "tadu": 2,
        "record": "fact",
        "name": "facts",
        "topics": {},
        "predicates": {},
    }


def test_a_dry_run_writes_nothing(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_repo / "dry"
    assert main(["fact", "init", "--dir", str(directory)]) == 0
    assert not directory.exists()
    assert "would write" in capsys.readouterr().out


def test_an_existing_manifest_is_not_replaced(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_repo / "twice"
    main(["fact", "init", "--dir", str(directory), "--write"])
    capsys.readouterr()
    assert main(["fact", "init", "--dir", str(directory), "--write"]) == 2
    assert "already exists" in capsys.readouterr().err


def test_outside_git_is_exit_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["fact", "init", "--dir", str(tmp_path / "facts"), "--write"]) == 2
    err = capsys.readouterr().err
    assert err.count("\n") == 1
    assert "git checkout" in err
    assert not (tmp_path / "facts").exists()


def test_losing_the_race_to_create_the_manifest_is_exit_two(
    fact_repo: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def lost(target: Path, _text: str) -> None:
        raise FileExistsError(17, "File exists", str(target))

    monkeypatch.setattr("tadu.run_fact_init.create_file_exclusively", lost)
    assert main(["fact", "init", "--dir", str(fact_repo / "raced"), "--write"]) == 2
    err = capsys.readouterr().err
    assert err.count("\n") == 1
    assert "tadu-facts.json already exists" in err
