from pathlib import Path

import pytest
from fact_add_argv import fact_add_argv
from fact_dir import fact_dir
from with_slashes import with_slashes

from tadu.cli import main


def test_outside_git_one_line_and_no_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([*fact_add_argv(tmp_path / "facts"), "--write"]) == 2
    err = capsys.readouterr().err
    assert err.count("\n") == 1
    assert "git checkout" in err
    assert list(tmp_path.iterdir()) == []


def test_a_directory_without_a_manifest(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["fact", "check", "f-aaaaaaaa", "--dir", str(fact_repo / "none")]) == 2
    assert "tadu fact init" in capsys.readouterr().err
    assert not (fact_repo / "none").exists()


def test_a_damaged_manifest(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    (directory / "tadu-facts.json").write_text('{"tadu": 2, "record": "fact", "bad": 1}')
    assert main(["fact", "check", "f-aaaaaaaa", "--dir", str(directory)]) == 2
    assert "bad: unknown key" in capsys.readouterr().err


def test_a_newer_manifest_stops_the_command(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    (directory / "tadu-facts.json").write_text('{"tadu": 3}')
    assert main(["fact", "check", "f-aaaaaaaa", "--dir", str(directory)]) == 2
    assert "upgrade tadu" in capsys.readouterr().err


def test_the_default_directory_is_facts(
    fact_repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(fact_repo)
    assert main(["fact", "init", "--write"]) == 0
    assert (fact_repo / "facts" / "tadu-facts.json").is_file()
    assert "facts/tadu-facts.json" in with_slashes(capsys.readouterr().out)
