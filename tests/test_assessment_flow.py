"""The acceptance tests of the design: nothing else moves, stale readings, no verifying or running."""

import io
import json
from pathlib import Path

import pytest
from assessment_repo import ONE, add, filled, form, group, object_to, opine, opinions, outputs, said
from record_repo import add_check, add_finding, record_repo, run
from sample_fact_repo import CLAIMED
from sample_fact_tree import A, B
from with_slashes import with_slashes

from tadu.cli import main


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = record_repo(tmp_path)
    manifest = root / "facts" / "tadu-facts.json"
    scan = {
        "scan": ["**/*.json", "reports/*.md", "near:**/*.json"],
        "evidence_roots": {"near": "."},
    }
    manifest.write_text(json.dumps(json.loads(manifest.read_text()) | scan))
    return root


def files(repo: Path) -> dict[Path, bytes]:
    return {
        f: f.read_bytes()
        for f in (repo / "facts").rglob("*")
        if f.is_file() and f.parent.name != "assessments"
    }


def test_nothing_else_moves(repo: Path) -> None:
    check = add_check(repo, "objection")
    finding = add_finding(repo, "deposit", "--fact", B, "--check", check)
    before, read = files(repo), outputs(repo)
    for one in (B, CLAIMED, finding, check):
        # the reason cites a superseded fact and matches the tripwire of a current one
        object_to(repo, one, reason=[f"Still awaiting the letter [[fact:{A}]]."])
    assert files(repo) == before
    assert outputs(repo) == read
    assert len(opinions(repo)) == 4


def test_another_file_of_that_folder_is_still_a_document(repo: Path) -> None:
    (repo / "facts" / "assessments").mkdir()
    (repo / "facts" / "assessments" / "old.json").write_text(f'{{"said": "[[fact:{B}]]"}}')
    assert "cited by: facts/assessments/old.json:1" in with_slashes(
        said(repo, "fact", "show", B)[1]
    )
    assert said(repo, "assessment", "list")[2] == ""


def test_a_stored_opinion_holds_what_the_form_said(repo: Path) -> None:
    given = filled(repo, B, confidence=0, verdict="disagree", independent=False)
    assert add(repo, given)[0] == 1
    assert add(repo, given, "--new-maker")[0] == 0
    (path,) = opinions(repo).values()
    stored = json.loads(path.read_text())
    assert {k: stored[k] for k in given if k != "assessed"} == {
        k: v for k, v in given.items() if k != "assessed"
    }
    assert (stored["id"], stored["created_by"]) == (path.stem, "agent:a")
    assert stored["assessed"] == stored["created"]
    assert main(["fmt", str(repo)]) == 0


def test_a_dry_run_writes_nothing(repo: Path) -> None:
    file = repo / ".git" / "answer.json"
    file.write_text(json.dumps(filled(repo, B)))
    base = ("assessment", "add", "--answer", str(file), "--by", "agent:a", "--new-maker")
    status, out, _ = said(repo, *base)
    assert (status, opinions(repo)) == (0, {})
    assert "dry run" in out


def test_a_stale_reading_is_refused_or_kept_as_outdated(repo: Path) -> None:
    check = add_check(repo, "objection")
    late = filled(repo, check, verdict="disagree", confidence=10)
    assert run(repo, "check", "set", check, "how+=Ask Ben", "--write") == 0
    status, _, err = add(repo, late, "--new-maker")
    assert (status, opinions(repo)) == (1, {})
    assert f"{check} changed since that brief" in err
    assert add(repo, late, "--new-maker", "--outdated")[0] == 0
    assert group(repo, check) == "recheck"


def test_the_answer_must_be_about_a_record_of_this_collection(repo: Path) -> None:
    status, _, err = add(repo, filled(repo, B) | {"of": B[:-1] + "9"}, "--new-maker")
    assert status == 1
    assert "holds no" in err
    assert said(repo, "assessment", "brief", B[:-1] + "9")[0] == 2
    assert said(repo, "assessment", "show", "n-00000000")[0] == 2


def test_opinions_never_verify(repo: Path) -> None:
    for model in (ONE, "other-labs/solver-3", "third-labs/judge"):
        opine(repo, CLAIMED, model=model, confidence=100)
    assert group(repo, CLAIMED) == "agreed"
    (path,) = (repo / "facts").glob(f"*/{CLAIMED}.json")
    assert json.loads(path.read_text())["state"] == "claimed"
    assert CLAIMED not in said(repo, "fact", "list", "--current")[1]


def test_no_command_runs_what_a_record_says(repo: Path) -> None:
    trap = repo / "trap"
    check = add_check(repo, "objection", "--how", f"touch {trap}", "--how", f"$(touch {trap})")
    one = object_to(repo, check, reason=[f"$(touch {trap})", f"`touch {trap}`"])
    for argv in (
        ("brief", check),
        ("list",),
        ("list", "--json"),
        ("show", check),
        ("settle", one, "--as", "stands", "--reason", f"$(touch {trap})", "--by", "a", "--write"),
        ("show", check),
    ):
        assert said(repo, "assessment", *argv)[0] == 0, argv
    for other in (["doctor"], ["fmt", "--write"], ["prime"]):
        main([*other, str(repo)])
    assert not trap.exists()


def test_the_form_comes_back_from_standard_input(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer = json.dumps(filled(repo, B, model="", reason=["Año"]), ensure_ascii=False).encode()
    base = ("assessment", "add", "--answer", "-", "--by", "owner", "--new-maker", "--write")
    # as Windows gives it: a code page that is not the bytes' encoding
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(answer), encoding="cp1252"))
    assert said(repo, *base)[0] == 1
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(answer), encoding="cp1252"))
    assert said(repo, *base, "--model", "web-labs/chat")[0] == 0
    assert "Año" in said(repo, "assessment", "show", B)[1]
    assert "web-labs/chat agree 95%" in said(repo, "assessment", "show", B)[1]
    assert set(form(repo, B)) >= {"of", "seen", "assessed"}
