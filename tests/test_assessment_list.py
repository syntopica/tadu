"""The queue: its groups, order, pages and filters, and objections that survive."""

import json
from pathlib import Path

import pytest
from assessment_repo import ONE, SAME, TWO, group, object_to, opine, opinions, said
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_repo import CLAIMED
from sample_fact_tree import A, B, C, D


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def both_agree(repo: Path, record_id: str, **over: object) -> None:
    for model in (ONE, TWO):
        opine(repo, record_id, model=model, **over)


def listed(repo: Path, *more: str) -> list[str]:
    out = said(repo, "assessment", "list", "--json", *more)[1]
    return [r["id"] for r in json.loads(out)["records"]]


def test_one_record_per_group_in_order_and_in_pages(repo: Path) -> None:
    checks = {s: add_check(repo, s) for s in ("wrong", "asked", "edited", "fresh", "clear")}
    object_to(repo, checks["wrong"])
    opine(repo, checks["asked"], verdict="doubt", confidence=60)
    object_to(repo, checks["edited"])
    assert run(repo, "check", "set", checks["edited"], "how+=Ask Ben", "--write") == 0
    both_agree(repo, checks["clear"])
    finding = add_finding(repo, "deposit", "--fact", B)
    looked = add_check(repo, "a-looked-at")
    opine(repo, looked)
    rest = [finding, checks["fresh"], looked, CLAIMED, B, D, C]
    order = [checks["wrong"], checks["asked"], checks["edited"], *rest, checks["clear"]]
    assert listed(repo, "--all") == order
    assert listed(repo) == order[:-1]
    pages = [listed(repo, "--all", "--limit", "4", "--offset", str(n)) for n in (0, 4, 8)]
    assert [one for page in pages for one in page] == order
    status, out, err = said(repo, "assessment", "list", "--limit", "1")
    assert (status, "add --offset 1" in err) == (0, True)
    assert out.splitlines()[0] == "1 disagree, 1 doubt, 1 recheck, 7 open, 1 agreed"
    heading = f"disagree {checks['wrong'][:10]} housing/wrong not-found: Any objection?"
    assert out.splitlines()[1] == heading
    assert out.splitlines()[2].startswith(f"  {ONE} disagree 20% opened 20")
    assert out.splitlines()[2].endswith(": It says so.")


def test_agreement_does_not_hide_a_disagreement(repo: Path) -> None:
    object_to(repo, B)
    for number in range(5):
        opine(repo, B, model=f"maker-{number}/m", confidence=100)
    assert group(repo, B) == "disagree"


def test_what_does_not_clear_a_record(repo: Path) -> None:
    opine(repo, B)
    for over in (
        {"model": SAME},
        {"model": TWO, "did": ["text"], "looked_at": []},
        {"model": TWO, "independent": False},
        {"model": TWO, "confidence": 79},
        {"model": TWO, "verdict": "unable", "confidence": None},
    ):
        opine(repo, B, **over)
        assert group(repo, B) == "open", over
    opine(repo, B, model=TWO, confidence=80)
    assert group(repo, B) == "agreed"


def test_a_stale_fact_and_a_finding_in_review_are_never_agreed(repo: Path) -> None:
    finding = add_finding(repo, "deposit", "--fact", A)
    for one in (D, finding):
        both_agree(repo, one)
        assert group(repo, one) == "open"
    assert f"open {finding[:10]} housing/deposit review:" in said(repo, "assessment", "list")[1]


def test_records_outside_the_list(repo: Path) -> None:
    assert (
        run(
            repo,
            "check",
            "add",
            "--topic",
            "housing",
            "--subject",
            "later",
            "--question",
            "Is it?",
            "--how",
            "Ask",
            "--by",
            "a",
            "--status",
            "pending",
            "--write",
        )
        == 0
    )
    assert group(repo, A) is None
    assert group(repo, records(repo, "checks")["later"].stem) is None
    object_to(repo, A)
    assert group(repo, A) is None
    assert "not listed f-aaaaaaaa" in said(repo, "assessment", "show", A)[1]


def test_objections_survive(repo: Path) -> None:
    same = add_check(repo, "same-model")
    object_to(repo, same)
    opine(repo, same)
    opine(repo, same, model=SAME)
    assert group(repo, same) == "disagree"
    edited = add_check(repo, "edited")
    object_to(repo, edited)
    assert run(repo, "check", "set", edited, "how+=Ask Ben", "--write") == 0
    both_agree(repo, edited)
    assert group(repo, edited) == "recheck"
    assert "(outdated): It says so." in said(repo, "assessment", "list")[1]
    old = add_finding(repo, "old", "--fact", B)
    object_to(repo, old)
    add_finding(repo, "new", "--fact", B, "--corrects", old)
    assert group(repo, old) == "recheck"
    pending = add_check(repo, "pending")
    object_to(repo, pending)
    assert run(repo, "check", "set", pending, "status=pending", "--write") == 0
    assert group(repo, pending) == "recheck"


def test_a_record_whose_looks_are_all_outdated_is_rechecked(repo: Path) -> None:
    check = add_check(repo, "objection")
    both_agree(repo, check)
    assert run(repo, "check", "set", check, "how+=Ask Ben", "--write") == 0
    assert group(repo, check) == "recheck"


def test_filters(repo: Path) -> None:
    check = add_check(repo, "objection", "--person", "landlord")
    plain = add_check(repo, "plain")
    object_to(repo, check)
    for more, found in (
        (("--group", "disagree"), [check]),
        (("--group", "disagree", "--group", "doubt"), [check]),
        (("--group", "disagree", "--group", "open", "--kind", "check"), [check, plain]),
        (("--kind", "check"), [check, plain]),
        (("--topic", "tax"), [C]),
        (("--subject", "plain"), [plain]),
        (("--person", "landlord", "--kind", "check"), [check]),
        (("--person", "law"), [C]),
    ):
        assert listed(repo, *more) == found, more


def test_without_a_model_or_maker(repo: Path) -> None:
    check = add_check(repo, "objection")
    just = ("--subject", "objection", "--without")
    opine(repo, check, did=["text"], looked_at=[])
    opine(repo, check, verdict="unable", confidence=None)
    assert listed(repo, *just, ONE) == [check]
    opine(repo, check, assessed="2026-02-01")
    for name, found in ((ONE, []), ("example-labs", []), (SAME, [check]), (TWO, [check])):
        assert listed(repo, *just, name) == found, name
    assert listed(repo, *just, ONE, "--since", "2026-02-01") == []
    assert listed(repo, *just, ONE, "--since", "2026-02-02") == [check]
    assert said(repo, "assessment", "list", "--since", "2026-02-02")[0] == 2


def test_a_broken_opinion_is_counted_aloud(repo: Path) -> None:
    one = object_to(repo, B)
    opinions(repo)[one].write_text("{")
    assert "left out 1 file of " in said(repo, "assessment", "list")[2]
