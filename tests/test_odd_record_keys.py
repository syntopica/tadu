"""A record whose keys hold what they must not stops no command with a traceback."""

import json
from pathlib import Path

import pytest
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_tree import B

from tadu.cli import main


def put(path: Path, **keys: object) -> None:
    path.write_text(json.dumps(json.loads(path.read_text()) | keys))


def test_doctor_reads_a_subject_that_is_a_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = record_repo(tmp_path)
    put(repo / f"facts/open/{B}.json", subject=["a"])
    assert main(["doctor", str(repo)]) == 1
    assert "subject: must be a slug" in capsys.readouterr().out


@pytest.mark.parametrize("record", ["letter", ["check"]], ids=["another", "a list"])
def test_a_record_of_no_kind_is_not_written(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], record: object
) -> None:
    repo = record_repo(tmp_path)
    check = add_check(repo, "objection")
    path = records(repo, "checks")["objection"]
    put(path, record=record)
    before = path.read_text()
    assert run(repo, "check", "set", check, "result=x", "--write") == 1
    assert "record: must be finding, check, assessment" in capsys.readouterr().err
    assert path.read_text() == before


def test_a_finding_on_a_fact_of_no_kind_can_be_reviewed(tmp_path: Path) -> None:
    repo = record_repo(tmp_path)
    finding = add_finding(repo, "deposit", "--fact", B)
    seen = json.loads(records(repo, "findings")["deposit"].read_text())["seen"]
    put(repo / f"facts/open/{B}.json", record="letter")
    assert run(repo, "finding", "review", finding, "--by", "agent:a", "--write") == 0
    assert json.loads(records(repo, "findings")["deposit"].read_text())["seen"] == seen
