"""How objections are closed and reopened, and who may do it."""

import json
import shutil
from pathlib import Path

import pytest
from assessment_repo import TWO, group, object_to, opine, opinions, said, settle
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_repo import CLAIMED
from sample_fact_tree import B


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def test_fixed_needs_a_change_and_stops_holding_without_it(repo: Path) -> None:
    check = add_check(repo, "objection")
    one = object_to(repo, check)
    assert settle(repo, one, "fixed") == 1
    before = records(repo, "checks")["objection"].read_text()
    assert run(repo, "check", "set", check, "how+=Ask Ben", "--write") == 0
    assert group(repo, check) == "recheck"
    assert settle(repo, one, "fixed") == 0
    opine(repo, check)
    assert group(repo, check) == "open"
    records(repo, "checks")["objection"].write_text(before)
    assert group(repo, check) == "disagree"
    entries = json.loads(opinions(repo)[one].read_text())["settlement"]
    assert [(e["as"], e["by"], e["reason"]) for e in entries] == [("fixed", "agent:a", "Because.")]


def test_a_corrected_finding_is_fixed_by_the_one_that_corrects_it(repo: Path) -> None:
    old = add_finding(repo, "old", "--fact", B)
    one = object_to(repo, old)
    add_finding(repo, "new", "--fact", B, "--corrects", old)
    assert settle(repo, one, "fixed") == 0
    assert group(repo, old) is None


def test_what_settle_refuses(repo: Path) -> None:
    check = add_check(repo, "objection")
    agreement, one = opine(repo, check), object_to(repo, check)
    assert settle(repo, agreement, "stands") == 1
    assert settle(repo, one, "reopened") == 1
    base = ("assessment", "settle", one, "--as", "stands", "--write")
    assert said(repo, *base, "--by", "agent:a")[0] == 2
    assert said(repo, *base, "--by", "agent:a", "--reason", " ")[0] == 1
    assert said(repo, *base, "--by", " ", "--reason", "x")[0] == 1
    assert settle(repo, one, "stands") == 0
    assert group(repo, check) == "open"
    assert settle(repo, one, "fixed") == 1
    assert settle(repo, one, "reopened") == 0
    assert group(repo, check) == "disagree"
    assert settle(repo, one[:10], "stands") == 0
    out = said(repo, "assessment", "show", check)[1]
    assert out.count("settlement: ") == 3
    assert "20% opened" in out


def test_an_invalid_agreement_stops_clearing(repo: Path) -> None:
    opine(repo, B)
    one = opine(repo, B, model=TWO)
    assert group(repo, B) == "agreed"
    assert settle(repo, one, "invalid") == 0
    assert group(repo, B) == "open"
    assert TWO not in said(repo, "assessment", "list")[1]
    assert "(invalid)" in said(repo, "assessment", "show", B)[1]


def test_only_a_person_settles_an_objection_to_a_verified_fact(repo: Path) -> None:
    for meaning in ("stands", "invalid"):
        one = object_to(repo, B)
        assert settle(repo, one, meaning) == 1
        assert settle(repo, one, meaning, by="owner") == 0
        assert settle(repo, one, "reopened") == 0
        assert group(repo, B) == "disagree"
        assert settle(repo, one, meaning, by="owner") == 0
    claimed = object_to(repo, CLAIMED)
    folder = repo / "facts"
    copy = folder / "closed" / f"{CLAIMED}.json"
    # an interrupted verify leaves the verified copy beside the claimed one
    shutil.copy(folder / "open" / f"{CLAIMED}.json", copy)
    copy.write_text(json.dumps(json.loads(copy.read_text()) | {"state": "verified"}))
    assert settle(repo, claimed, "stands") == 1
    copy.unlink()
    assert settle(repo, claimed, "stands") == 0
    finding = add_finding(repo, "deposit", "--fact", B)
    assert settle(repo, object_to(repo, finding), "stands") == 0


def test_two_settled_disagreements_are_not_an_agreement(repo: Path) -> None:
    for model in ("a-labs/m", "b-labs/m"):
        assert settle(repo, object_to(repo, CLAIMED, model=model), "stands") == 0
    assert group(repo, CLAIMED) == "open"
    assert said(repo, "assessment", "list")[1].count("(settled)") == 2


def test_a_broken_opinion_cannot_be_settled(repo: Path) -> None:
    one = object_to(repo, B)
    path = opinions(repo)[one]
    path.write_text(json.dumps(json.loads(path.read_text()) | {"settlement": "stands"}))
    assert settle(repo, one, "invalid") == 1
    assert settle(repo, "a-00000000", "invalid") == 2
