"""The fingerprint table of the design, both ways, and the published vectors."""

import json
from pathlib import Path

import pytest
from assessment_repo import form
from claimed_fact import claimed_fact
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_repo import CLAIMED
from sample_fact_tree import B, fact

from tadu.fact_index import FactIndex
from tadu.record_fingerprint import record_fingerprint
from tadu.record_index import RecordIndex

VECTORS = json.loads(
    (Path(__file__).resolve().parent.parent / "spec" / "assessment-seen-vectors.json").read_text()
)
NEXT = "f-eeeeeeee-0000-4000-8000-000000000006"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = record_repo(tmp_path)
    (root / "facts" / "proof.txt").write_text("nothing")
    return root


def put(repo: Path, item: dict[str, object]) -> None:
    folder = "open" if item["state"] == "claimed" else "closed"
    (repo / "facts" / folder / f"{item['id']}.json").write_text(json.dumps(item))


def edit(path: Path, **keys: object) -> str:
    """Change keys of a file (None removes one); the text it had."""
    before = path.read_text()
    changed = json.loads(before) | keys
    path.write_text(json.dumps({k: v for k, v in changed.items() if v is not None}))
    return before


def test_a_fact(repo: Path) -> None:
    path = repo / "facts" / "open" / f"{CLAIMED}.json"
    seen = form(repo, CLAIMED)["seen"]
    for keys in (
        {"value": "2026-01-01"},
        {"statement": ["Other."]},
        {"as_of": "2026-01-01"},
        {"title": "Other"},
        {"sources": [{"kind": "attestation", "by": "someone"}]},
        {"sources": None},
    ):
        before = edit(path, **keys)
        assert form(repo, CLAIMED)["seen"] != seen, keys
        path.write_text(before)
        assert form(repo, CLAIMED)["seen"] == seen
    sources = json.loads(path.read_text())["sources"]
    checked = [s | {"checks": {"hash": "ok"}} for s in sources]
    edit(path, notes=["n"], review_after="2026-01-01", state="verified", sources=checked)
    assert form(repo, CLAIMED)["seen"] == seen


def test_a_finding(repo: Path) -> None:
    check = add_check(repo, "objection")
    finding = add_finding(repo, "deposit", "--fact", CLAIMED, "--check", check)
    path = records(repo, "findings")["deposit"]
    seen = form(repo, finding)["seen"]
    stamps = json.loads(path.read_text())["seen"]
    alone = {"checks": None, "seen": {CLAIMED: stamps[CLAIMED]}}
    for keys in ({"statement": ["Other."]}, {"strength": "risk"}, alone):
        before = edit(path, **keys)
        assert form(repo, finding)["seen"] != seen, keys
        path.write_text(before)
    below = records(repo, "checks")["objection"]
    claimed = repo / "facts" / "open" / f"{CLAIMED}.json"
    moves: tuple[tuple[Path, dict[str, object]], ...] = (
        (below, {"evidence": ["proof.txt"]}),
        (below, {"how": ["Ask Ben"]}),
        (claimed, {"sources": [{"kind": "attestation", "by": "someone"}]}),
        (claimed, {"state": "refuted"}),
        (claimed, {"state": "dropped"}),
    )
    for under, changed in moves:
        before = edit(under, **changed)
        assert form(repo, finding)["seen"] != seen, changed
        under.write_text(before)
    edit(below, checked="2026-01-01", notes=["again"])
    assert run(repo, "finding", "review", finding, "--by", "owner", "--write") == 0
    assert form(repo, finding)["seen"] == seen


@pytest.mark.parametrize("value", ["2026-04-01", None])
def test_a_successor_counts_before_the_finding_is_reviewed(repo: Path, value: object) -> None:
    finding = add_finding(repo, "deposit", "--fact", B)
    seen = form(repo, finding)["seen"]
    put(repo, claimed_fact(NEXT, subject="a", supersedes=B, value=value))
    assert form(repo, finding)["seen"] == seen
    (repo / "facts" / "open" / f"{NEXT}.json").unlink()
    put(repo, fact(NEXT, subject="a", supersedes=B, value=value))
    assert form(repo, finding)["seen"] != seen


def test_a_support_that_is_gone_is_not_one_that_cannot_be_read(repo: Path) -> None:
    check = add_check(repo, "objection")
    finding = add_finding(repo, "deposit", "--check", check)
    path = records(repo, "checks")["objection"]
    seen = [form(repo, finding)["seen"]]
    path.write_text("{")
    seen.append(form(repo, finding)["seen"])
    path.unlink()
    seen.append(form(repo, finding)["seen"])
    assert len(set(seen)) == 3


def test_a_check(repo: Path) -> None:
    check = add_check(repo, "objection")
    seen = form(repo, check)["seen"]
    for word in ("how+=Ask Ben", "result=One.", "status=unanswered", "evidence=proof.txt"):
        path = records(repo, "checks")["objection"]
        before = path.read_text()
        assert run(repo, "check", "set", check, word, "--write") == 0
        assert form(repo, check)["seen"] != seen, word
        path.write_text(before)
    assert run(repo, "check", "set", check, "checked=2026-01-01", "notes=Again", "--write") == 0
    assert form(repo, check)["seen"] == seen


def test_fmt_changes_no_fingerprint(repo: Path) -> None:
    check = add_check(repo, "objection")
    seen = form(repo, check)["seen"]
    edit(records(repo, "checks")["objection"], evidence=[])
    assert form(repo, check)["seen"] == seen


def test_the_vectors() -> None:
    assert len(VECTORS["cases"]) >= 8
    for vector in VECTORS["cases"]:
        given = [VECTORS["records"][name] for name in vector["given"]]
        held = {r["id"]: (None, r) for r in given}
        kinds = {p: {i: r for i, r in held.items() if i[0] == p} for p in "fnc"}
        successors = {
            r["supersedes"]: (i,) for i, (_, r) in kinds["f"].items() if "supersedes" in r
        }
        facts = FactIndex((), kinds["f"], successors)  # type: ignore[arg-type]
        index = RecordIndex(facts, kinds["n"], kinds["c"], {})  # type: ignore[arg-type]
        assert record_fingerprint(index, vector["of"]) == vector["seen"], vector["case"]


def test_the_same_content_under_another_id_differs(repo: Path) -> None:
    first, second = add_check(repo, "objection"), add_check(repo, "other")
    edit(records(repo, "checks")["other"], subject="objection")
    assert form(repo, first)["seen"] != form(repo, second)["seen"]


def test_nothing_to_read_has_no_fingerprint() -> None:
    assert record_fingerprint(RecordIndex(FactIndex((), {}, {}), {}, {}, {}), B) is None
