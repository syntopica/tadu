"""A change to a record or a fact never writes over a list it could not read."""

import json
from pathlib import Path

import pytest
from fact_dir import claimed_fact_file, fact_dir
from record_repo import add_check, record_repo, records, run

from tadu.cli import main


@pytest.mark.parametrize(
    ("change", "why"),
    [("notes+=", "notes: += needs a text"), ("notes-=", "notes: -= needs a text")],
)
def test_an_empty_text_adds_and_removes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], change: str, why: str
) -> None:
    repo = record_repo(tmp_path)
    check = add_check(repo, "objection", "--note", "Kept.")
    assert run(repo, "check", "set", check, change, "--write") == 1
    assert why in capsys.readouterr().err
    assert json.loads(records(repo, "checks")["objection"].read_text())["notes"] == ["Kept."]


def test_a_record_with_a_text_for_a_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = record_repo(tmp_path)
    check = add_check(repo, "objection")
    file = records(repo, "checks")["objection"]
    file.write_text(json.dumps(json.loads(file.read_text()) | {"notes": "By hand."}))
    before = file.read_text()
    assert run(repo, "check", "set", check, "notes+=Next.", "--write") == 1
    assert "notes: holds something other than a list" in capsys.readouterr().err
    assert file.read_text() == before


def test_a_fact_with_one_source_outside_a_list(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    source = {"kind": "attestation", "by": "a", "date": "2026-01-01", "quote": "q"}
    path.write_text(json.dumps(json.loads(path.read_text()) | {"sources": source}))
    before = path.read_text()
    argv = ["fact", "source", path.stem, "url", "--dir", str(directory), "--write"]
    assert main([*argv, "--url", "u", "--retrieved", "2026-01-01", "--quote", "q"]) == 1
    assert "sources: holds something other than a list" in capsys.readouterr().err
    assert path.read_text() == before
