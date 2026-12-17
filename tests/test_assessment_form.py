"""What the form of an opinion accepts and refuses, through the command line."""

import json
from pathlib import Path

import pytest
from assessment_repo import add, filled, opine, opinions, said
from record_repo import add_check, add_finding, record_repo
from sample_fact_tree import B


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def test_refused(repo: Path) -> None:
    good = filled(repo, B)
    for over, text in (
        ({"confidence": 49}, "agree at 49 contradicts itself"),
        ({"verdict": "disagree", "confidence": 51}, "not how sure you are"),
        ({"confidence": 101}, "from 0 to 100"),
        ({"confidence": True}, "from 0 to 100"),
        ({"confidence": None}, "from 0 to 100"),
        ({"looked_at": []}, "looked_at: required"),
        ({"did": ["text", "opened"]}, 'did: must be ["text"] alone'),
        ({"did": ["guessed"]}, "did: must be"),
        ({"did": ["opened", "opened"]}, "names something twice"),
        ({"did": ["opened", "supports"]}, "only a finding rests on"),
        ({"did": []}, "did: required"),
        ({"verdict": "unable"}, "gives none"),
        ({"verdict": "maybe", "confidence": 60}, "verdict: must be one of"),
        ({"verdict": ""}, "verdict: required"),
        ({"model": "reader"}, "model: must be <maker>/<model>"),
        ({"model": "Example/Reader"}, "model: must be <maker>/<model>"),
        ({"model": ""}, "model: required"),
        ({"independent": None}, "independent: required"),
        ({"independent": "yes"}, "independent: must be true or false"),
        ({"reason": []}, "reason: required"),
        ({"seen": "v1:sha256:0"}, "seen: must be the fingerprint"),
        ({"of": "t-1"}, "of: must be the id"),
        ({"assessed": "yesterday"}, "assessed: must be a real day"),
        ({"settlement": []}, "settlement: not a key of the form"),
        ({"id": "a-1", "x-team": 1}, "x-team: not a key of the form"),
    ):
        status, _, err = add(repo, good | over, "--new-maker")
        assert (status, text in err) == (1, True), (over, err)
    assert opinions(repo) == {}


def test_supports_is_a_look_at_a_finding_only(repo: Path) -> None:
    check = add_check(repo, "objection")
    finding = add_finding(repo, "deposit", "--check", check)
    opine(repo, finding, did=["supports"], looked_at=["the check under it"])
    assert add(repo, filled(repo, check, did=["supports"]))[0] == 1


def test_accepted_and_kept(repo: Path) -> None:
    cases: tuple[dict[str, object], ...] = (
        {"confidence": 65},
        {"verdict": "doubt", "confidence": 0},
        {"independent": False},
        {"did": ["text"], "looked_at": []},
        {"verdict": "unable", "confidence": None, "did": [], "looked_at": []},
    )
    for over in cases:
        one = opine(repo, B, **over)
        stored = json.loads(opinions(repo)[one].read_text())
        for key, value in over.items():
            assert stored.get(key) == (value if value not in (None, []) else None), key


def test_a_new_maker_is_named(repo: Path) -> None:
    status, _, err = add(repo, filled(repo, B))
    assert (status, "known: none" in err) == (1, True)
    opine(repo, B)
    assert add(repo, filled(repo, B, model="example-labs/reader-9"))[0] == 0
    status, _, err = add(repo, filled(repo, B, model="examplelabs/reader-9"))
    assert (status, "examplelabs is new here (known: example-labs)" in err) == (1, True)


def test_an_answer_that_is_not_the_form(repo: Path) -> None:
    file = repo / ".git" / "answer.json"
    base = ("assessment", "add", "--answer", str(file), "--by", "a", "--write")
    for text, why in (("I agree.", "not the JSON form"), ("[]", "must be the JSON object")):
        file.write_text(text)
        status, _, err = said(repo, *base)
        assert (status, why in err) == (1, True)
    file.unlink()
    assert said(repo, *base)[0] == 1
