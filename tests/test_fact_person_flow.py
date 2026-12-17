"""Whom facts are about: rules in the manifest, never a change to a sealed file."""

import json
from datetime import date
from pathlib import Path

import pytest
from record_repo import RULES, add_finding, record_repo, run
from sample_fact_tree import A, B, C

from tadu.checkout_fact_findings import checkout_fact_findings


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def rules(repo: Path, **change: object) -> list[tuple[str, str]]:
    path = repo / "facts" / "tadu-facts.json"
    path.write_text(json.dumps(json.loads(path.read_text()) | change))
    found = checkout_fact_findings(repo, date(2026, 5, 2))
    return [(f.code, f.message) for f in found if f.code[0] == "K"]


def listed(repo: Path, person: str, capsys: pytest.CaptureFixture[str]) -> list[str]:
    capsys.readouterr()
    assert run(repo, "fact", "list", "--json", "--person", person) == 0
    return [fact["id"] for fact in json.loads(capsys.readouterr().out)]


def test_a_sealed_fact_is_listed_under_each_person(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = next((repo / "facts").glob(f"*/{B}.json"))
    before = path.read_bytes()
    assert B in listed(repo, "tenant", capsys)
    assert listed(repo, "tenant", capsys) == listed(repo, "landlord", capsys)
    assert listed(repo, "law", capsys) == [C]
    assert listed(repo, "nobody", capsys) == []
    assert path.read_bytes() == before


def test_every_matching_rule_adds_its_persons(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert rules(repo, person_rules=[*RULES, {"match": "/a$", "persons": ["law"]}]) == []
    finding = add_finding(repo, "deposit", "--fact", B)
    capsys.readouterr()
    assert run(repo, "fact", "show", B) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "persons: landlord, law, tenant" in lines
    assert f"finding: {finding} held housing/deposit" in lines
    assert run(repo, "fact", "show", A) == 0
    assert "finding:" not in capsys.readouterr().out


def test_a_live_fact_no_rule_matches_is_reported_once(repo: Path) -> None:
    assert rules(repo, person_rules=RULES[1:]) == [("K004", "no person rule matches tax/c")]
    assert rules(repo, person_rules=[]) == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"person_rules": [{"match": "(a+)+$", "persons": ["law"]}]}, "can hang"),
        ({"person_rules": [{"match": "a", "persons": ["zed"]}]}, "zed is not declared"),
        ({"person_rules": [{"match": "(", "persons": ["law"]}]}, "person_rules[0]:"),
        ({"person_rules": [{"match": "a"}]}, "with match and persons"),
        ({"person_rules": [{"match": "a", "persons": []}]}, "non-empty list"),
        ({"person_rules": {}}, "must be a list"),
        ({"persons": {"neutral": "Nobody"}, "person_rules": []}, "other than neutral"),
        ({"persons": {"Not A Slug": "x"}, "person_rules": []}, "must be a slug"),
    ],
)
def test_a_bad_declaration_is_k001(repo: Path, change: dict[str, object], message: str) -> None:
    found = rules(repo, **change)
    assert [code for code, _ in found] == ["K001"]
    assert message in found[0][1]
