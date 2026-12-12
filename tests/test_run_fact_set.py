import json
from pathlib import Path

import pytest
from fact_dir import claimed_fact_file, fact_dir

from tadu.cli import main
from tadu.rewrite_fact_file import rewrite_fact_file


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


@pytest.mark.parametrize("change", ["notes=[1]", "notes=[1.5]", 'related=["x"]', 'links=[" "]'])
def test_bad_list_values_are_exit_one_and_leave_the_file(
    fact_repo: Path, capsys: pytest.CaptureFixture[str], change: str
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_bytes()
    assert main(["fact", "set", path.stem, change, "--dir", str(directory), "--write"]) == 1
    assert "tadu fact set:" in capsys.readouterr().err
    assert path.read_bytes() == before
    assert main(["fact", "check", path.stem, "--dir", str(directory)]) == 0


def test_an_empty_value_removes_an_optional_key(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    argv = ["fact", "set", path.stem, "--dir", str(directory), "--write"]
    assert main([*argv, "notes=n", "review_after=2027-01-01"]) == 0
    assert json.loads(path.read_text())["notes"] == ["n"]
    assert main([*argv, "notes=", "review_after="]) == 0
    assert not {"notes", "review_after"} & set(json.loads(path.read_text()))


def test_a_required_key_cannot_be_emptied(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_bytes()
    assert main(["fact", "set", path.stem, "title=", "--dir", str(directory), "--write"]) == 1
    assert "title: required, cannot be cleared" in capsys.readouterr().err
    assert path.read_bytes() == before


def test_a_file_edited_between_read_and_write_is_left_alone(
    fact_repo: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)

    def edited_first(target: Path, text: str, before: str) -> None:
        target.write_text("edited by someone else")
        rewrite_fact_file(target, text, before)

    monkeypatch.setattr("tadu.save_fact.rewrite_fact_file", edited_first)
    assert main(["fact", "set", path.stem, "title=N", "--dir", str(directory), "--write"]) == 1
    assert "changed since tadu read it" in capsys.readouterr().err
    assert path.read_text() == "edited by someone else"


def test_a_hang_prone_tripwire_is_exit_one(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_text()
    argv = ["fact", "set", path.stem, 'tripwires=["(a+)+$"]', "--dir", str(directory), "--write"]
    assert main(argv) == 1
    assert "tripwires[0]: a repeated group holds a repeat" in capsys.readouterr().err
    assert path.read_text() == before


def test_a_huge_repeat_count_in_a_tripwire_is_exit_one(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    argv = ["fact", "set", path.stem, 'tripwires=["a{99999999999}"]', "--dir", str(directory)]
    assert main(argv) == 1
    assert "tripwires[0]: " in capsys.readouterr().err
