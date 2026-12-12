import json
from pathlib import Path

import pytest
from fact_add_argv import fact_add_argv
from fact_dir import fact_dir

from tadu.cli import main


def written(directory: Path) -> list[Path]:
    return sorted((directory / "open").glob("f-*.json"))


def test_add_writes_a_claimed_fact(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    assert main([*fact_add_argv(directory), "--write"]) == 0
    [path] = written(directory)
    fact = json.loads(path.read_text())
    assert (fact["state"], fact["value"], fact["created_by"]) == (
        "claimed",
        "2026-03-14",
        "agent:claude",
    )
    assert path.name == f"{fact['id']}.json"


def test_without_write_nothing_is_written(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    assert main(fact_add_argv(directory)) == 0
    assert written(directory) == []
    assert "dry run: add --write" in capsys.readouterr().out


def test_similar_facts_come_first(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    main([*fact_add_argv(directory), "--write"])
    capsys.readouterr()
    main(fact_add_argv(directory))
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("similar: f-")
    assert 'claimed value="2026-03-14" as_of=2026-03-14' in lines[0]
    assert lines[1].startswith("tadu fact add: would write")


def test_a_document_source_gets_its_hash(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    (directory / "letter.txt").write_text("Notified on 14 March 2026")
    argv = [*fact_add_argv(directory), "--source-kind", "document", "--path", "letter.txt"]
    assert main([*argv, "--quote", "notified on 14 march", "--write"]) == 0
    [source] = json.loads(written(directory)[0].read_text())["sources"]
    assert len(source["sha256"]) == 64


def test_a_value_of_the_wrong_type_is_exit_one(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    argv = fact_add_argv(directory)
    argv[argv.index("2026-03-14")] = "soon"
    assert main([*argv, "--write"]) == 1
    assert "tadu fact add: value: date must be" in capsys.readouterr().err
    assert written(directory) == []


def test_an_option_the_kind_does_not_take_is_exit_two(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = [*fact_add_argv(fact_dir(fact_repo)), "--source-kind", "url", "--path", "x"]
    assert main([*argv, "--write"]) == 2
    assert "--path not valid for a url source" in capsys.readouterr().err
