"""The acceptance path of the design: what happens to a finding when its ground moves."""

import json
from datetime import date
from pathlib import Path

import pytest
from claimed_fact import claimed_fact
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_tree import A, B, C, D, fact

from tadu.checkout_fact_findings import checkout_fact_findings

TODAY = date(2026, 5, 2)
E = "f-eeeeeeee-0000-4000-8000-000000000006"
OTHER = "f-ffffffff-0000-4000-8000-000000000007"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = record_repo(tmp_path)
    put(root, claimed_fact(E, subject="own", value="2026-03-01", as_of="2026-05-01"))
    return root


def put(repo: Path, item: dict[str, object]) -> Path:
    folder = "open" if item["state"] == "claimed" else "closed"
    for old in (repo / "facts").glob(f"*/{item['id']}.json"):
        old.unlink()
    path = repo / "facts" / folder / f"{item['id']}.json"
    path.write_text(json.dumps(item))
    return path


def messages(repo: Path, today: date = TODAY) -> list[tuple[str, str]]:
    found = checkout_fact_findings(repo, today)
    return [(f.code, f.message) for f in found if f.code[0] == "N"]


def codes(repo: Path, today: date = TODAY) -> list[str]:
    return [code for code, _ in messages(repo, today)]


def test_a_finding_on_standing_facts_gives_no_message(repo: Path) -> None:
    add_finding(repo, "deposit", "--fact", B, "--fact", E[:10], "--fact", C)
    assert codes(repo) == []
    stored = json.loads(records(repo, "findings")["deposit"].read_text())
    assert stored["facts"] == [B, E, C]
    assert set(stored["seen"]) == {B, E, C}
    assert stored["reviewed_by"] == "agent:a"


def test_a_superseded_fact_names_its_successor_and_review_swaps_it(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    finding = add_finding(repo, "deposit", "--fact", B)
    put(repo, fact(OTHER, subject="a", as_of="2026-04-20", value="2026-04-20", supersedes=B))
    assert messages(repo) == [("N001", f"review it: {B} is superseded by {OTHER}")]
    capsys.readouterr()
    before = records(repo, "findings")["deposit"].read_text()
    assert run(repo, "finding", "review", finding, "--by", "agent:b") == 0
    shown = capsys.readouterr().out
    assert 'value="2026-03-20": superseded by' in shown
    assert shown.splitlines()[0].endswith('value="2026-04-20"')
    assert records(repo, "findings")["deposit"].read_text() == before
    assert run(repo, "finding", "review", finding, "--by", "agent:b", "--write") == 0
    stored = json.loads(records(repo, "findings")["deposit"].read_text())
    assert (stored["facts"], stored["reviewed_by"], stored["created_by"]) == (
        [OTHER],
        "agent:b",
        "agent:a",
    )
    assert codes(repo) == []


@pytest.mark.parametrize("how", ["retracted", "refuted", "dropped", "fork"])
def test_a_fallen_fact_is_an_error_review_cannot_settle(
    repo: Path, how: str, capsys: pytest.CaptureFixture[str]
) -> None:
    finding = add_finding(repo, "deposit", "--fact", B, "--fact", E)
    if how == "retracted":
        put(repo, fact(OTHER, subject="a", as_of="2026-04-20", value=None, supersedes=B))
    elif how == "fork":
        put(repo, fact(OTHER, subject="a", as_of="2026-04-20", supersedes=B))
        put(repo, fact(OTHER.replace("7", "8"), subject="a", as_of="2026-04-21", supersedes=B))
    else:
        closed = claimed_fact(E, subject="own", closed="2026-05-02", resolution="Shown false.")
        put(repo, closed | {"state": how})
    found = messages(repo)
    assert [code for code, _ in found] == ["N001"]
    said = {"fork": "by a chain that forks", "retracted": f"retracted by {OTHER}"}
    assert said.get(how, f"{how}: Shown false.") in found[0][1]
    assert run(repo, "finding", "review", finding, "--by", "agent:b", "--write") == 1
    assert "change the finding or correct it" in capsys.readouterr().err


def test_an_edited_claim_asks_for_a_review_and_a_new_source_does_not(repo: Path) -> None:
    finding = add_finding(repo, "deposit", "--fact", E)
    own = claimed_fact(E, subject="own", value="2026-03-01", as_of="2026-05-01")
    put(repo, own | {"notes": ["Seen again."], "as_of": "2026-05-02"})
    assert codes(repo) == []
    put(repo, fact(E, subject="own", value="2026-03-01", as_of="2026-05-01"))
    assert codes(repo) == []
    put(repo, own | {"value": "2026-03-02"})
    assert messages(repo) == [("N003", f"review it: {E} is edited since the last review")]
    assert run(repo, "finding", "review", finding, "--by", "owner", "--write") == 0
    assert codes(repo) == []


def test_a_check_that_came_out_differently_asks_for_a_review(repo: Path) -> None:
    check = add_check(repo, "objection")
    add_finding(repo, "deposit", "--check", check)
    assert run(repo, "check", "set", check, "result=A letter of May", "--write") == 0
    assert messages(repo) == [("N003", f"review it: {check} is changed since the last review")]


def test_review_does_not_silence_a_fact_past_its_date(repo: Path) -> None:
    finding = add_finding(repo, "deposit", "--fact", D)
    assert codes(repo, date(2025, 12, 31)) == []
    assert codes(repo) == ["N002"]
    assert run(repo, "finding", "review", finding, "--by", "owner", "--write") == 0
    assert codes(repo) == ["N002"]


def test_a_claimed_fact_grows_old_too(repo: Path) -> None:
    put(repo, claimed_fact(E, subject="own", as_of="2026-05-01", review_after="2026-05-10"))
    add_finding(repo, "deposit", "--fact", E)
    assert codes(repo) == []
    assert codes(repo, date(2026, 5, 11)) == ["N002"]


def test_a_corrected_finding_goes_silent(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    old = add_finding(repo, "deposit", "--fact", D)
    new = add_finding(repo, "again", "--fact", B, "--corrects", old[:10], "--correction", "Wrong.")
    assert codes(repo) == []
    capsys.readouterr()
    base = ("finding", "add", "--topic", "housing", "--subject", "x", "--strength", "risk")
    rest = ("--statement", "No.", "--fact", B, "--by", "owner", "--corrects", old)
    assert run(repo, *base, *rest) == 1
    assert f"corrects: {new} already corrects {old}" in capsys.readouterr().err


def test_bad_corrections_and_unknown_ids_are_errors(repo: Path) -> None:
    old = add_finding(repo, "deposit", "--fact", B)
    for subject in ("one", "two"):
        add_finding(repo, subject, "--fact", B)
        path = records(repo, "findings")[subject]
        path.write_text(json.dumps(json.loads(path.read_text()) | {"corrects": old}))
    found = messages(repo)
    assert [code for code, _ in found] == ["N004", "N004"]
    assert all("which another finding corrects too" in text for _, text in found)
    one, two = (records(repo, "findings")[s] for s in ("one", "two"))
    one.write_text(json.dumps(json.loads(one.read_text()) | {"corrects": two.stem}))
    two.write_text(json.dumps(json.loads(two.read_text()) | {"corrects": one.stem}))
    assert all("returns to itself" in text for _, text in messages(repo))
    assert len(messages(repo)) == 2
    two.unlink()
    assert [t for _, t in messages(repo)] == [
        f"corrects {two.stem}, which this collection does not hold"
    ]
    one.unlink()
    next((repo / "facts").glob(f"*/{B}.json")).unlink()
    assert (("N004", f"review it: {B} is unknown or unreadable")) in messages(repo)


def test_a_fact_keeps_the_same_bytes_under_findings(repo: Path) -> None:
    path = next((repo / "facts").glob(f"*/{A}.json"))
    before = path.read_bytes()
    add_finding(repo, "deposit", "--fact", A)
    assert path.read_bytes() == before
    assert codes(repo) == ["N001"]
