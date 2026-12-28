"""The acceptance path of the design for checks."""

import json
from datetime import date
from pathlib import Path

import pytest
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_tree import B

from tadu.checkout_fact_findings import checkout_fact_findings
from tadu.cli import main


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = record_repo(tmp_path)
    (root / "facts" / "proof").mkdir()
    (root / "facts" / "proof" / "search.txt").write_text("nothing")
    return root


def codes(repo: Path) -> list[str]:
    found = checkout_fact_findings(repo, date(2026, 5, 2))
    return [f.code for f in found if Path(f.path).parent.name in {"checks", "findings"}]


def test_looked_for_and_not_there_is_a_result(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    check = add_check(repo, "objection", "--evidence", "proof", "--evidence", "proof/search.txt")
    stored = json.loads(records(repo, "checks")["objection"].read_text())
    assert (stored["status"], stored["checked"]) == ("not-found", stored["created"])
    assert codes(repo) == []
    finding = add_finding(repo, "deposit", "--check", check[:10])
    capsys.readouterr()
    assert run(repo, "check", "show", check[:10]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "how: Search the mailbox" in lines
    assert "evidence: proof" in lines
    assert f"finding: {finding} held housing/deposit" in lines


def test_the_same_outcome_is_silent_and_another_asks_for_a_review(repo: Path) -> None:
    check = add_check(repo, "objection")
    add_finding(repo, "deposit", "--check", check)
    assert run(repo, "check", "set", check, "checked=2026-05-01", "how+=Ask Ben", "--write") == 0
    assert codes(repo) == []
    assert run(repo, "check", "set", check, "status=answered", "result=One.", "--write") == 0
    assert codes(repo) == ["N003"]
    finding = records(repo, "findings")["deposit"].stem
    assert run(repo, "finding", "review", finding, "--by", "owner", "--write") == 0
    assert codes(repo) == []


def test_lost_evidence_warns_and_new_evidence_must_exist(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    check = add_check(repo, "objection", "--evidence", "proof/search.txt")
    (repo / "facts" / "proof" / "search.txt").unlink()
    assert codes(repo) == ["V009"]
    assert run(repo, "check", "set", check, "notes=Moved", "--write") == 0
    assert run(repo, "check", "set", check, "evidence+=proof/other.txt", "--write") == 1
    assert run(repo, "check", "set", check, "evidence+=../../x", "--write") == 1
    assert "evidence[0]" in capsys.readouterr().err


def test_no_command_runs_what_how_says(repo: Path) -> None:
    trap = repo / "trap"
    check = add_check(repo, "objection", "--how", f"touch {trap}", "--how", f"$(touch {trap})")
    finding = add_finding(repo, "deposit", "--check", check, "--fact", B)
    for argv in (
        ("check", "list"),
        ("check", "list", "--json"),
        ("check", "show", check),
        ("check", "set", check, "notes=x", "--write"),
        ("finding", "list"),
        ("finding", "show", finding),
        ("finding", "review", finding, "--by", "owner", "--write"),
        ("fact", "show", B),
    ):
        assert run(repo, *argv) == 0, argv
    for other in (["doctor"], ["fmt", "--write"], ["prime"]):
        main([*other, str(repo)])
    assert not trap.exists()


def test_a_pending_check_needs_no_result(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    base = ("check", "add", "--topic", "housing", "--subject", "later", "--question", "Is it?")
    rest = ("--how", "Ask", "--by", "owner", "--write")
    assert run(repo, *base, *rest, "--status", "pending") == 0
    assert "checked" not in json.loads(records(repo, "checks")["later"].read_text())
    assert run(repo, *base, *rest, "--status", "answered") == 1
    assert "result: required unless the check is pending" in capsys.readouterr().err


def test_list_filters_by_status_person_and_topic(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    check = add_check(repo, "objection", "--person", "landlord")
    for more, hit in (
        ((), True),
        (("--status", "not-found", "--person", "landlord", "--topic", "housing"), True),
        (("--status", "pending"), False),
        (("--person", "tenant"), False),
        (("--topic", "tax"), False),
        (("--subject", "objection"), True),
    ):
        capsys.readouterr()
        assert run(repo, "check", "list", *more) == 0
        line = f"{check} not-found housing/objection checked="
        assert capsys.readouterr().out.startswith(line) == hit, more
    assert run(repo, "check", "list", "--json") == 0
    assert json.loads(capsys.readouterr().out)[0]["id"] == check
