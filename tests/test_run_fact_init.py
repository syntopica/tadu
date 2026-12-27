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


@pytest.mark.parametrize(
    ("place", "said"),
    [
        ("facts/more", "inside the collection at facts"),
        (".tadu/facts", "inside .tadu/"),
        (".", "facts/tadu-facts.json would be inside the collection at ."),
    ],
)
def test_a_place_doctor_would_refuse_gets_no_manifest(
    fact_repo: Path, place: str, said: str, capsys: pytest.CaptureFixture[str]
) -> None:
    (fact_repo / ".tadu").mkdir(exist_ok=True)
    (fact_repo / ".tadu" / "tadu.json").write_text('{"tadu": 2}')
    main(["fact", "init", "--dir", str(fact_repo / "facts"), "--write"])
    for write in ([], ["--write"]):
        assert main(["fact", "init", "--dir", str(fact_repo / place), *write]) == 2
        assert said in capsys.readouterr().err
    assert not (fact_repo / place / "tadu-facts.json").exists()


def test_a_problem_that_was_there_before_stops_no_new_collection(fact_repo: Path) -> None:
    for place in ("facts", "facts/more"):
        (fact_repo / place).mkdir(parents=True, exist_ok=True)
        (fact_repo / place / "tadu-facts.json").write_text("{}")
    assert main(["fact", "init", "--dir", str(fact_repo / "other"), "--write"]) == 0
    assert (fact_repo / "other" / "tadu-facts.json").is_file()
