import json
import shutil
from pathlib import Path

import pytest
from fact_history_repo import fact_file
from git_repo import commit, git, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B
from sealed_fact import sealed_fact

from tadu.deleted_collection_findings import deleted_collection_findings
from tadu.history_error import HistoryError
from tadu.verified_history import verified_history


def collection_repo(root: Path, where: str = "facts") -> Path:
    git_repo(root)
    files = {f"{where}/tadu-facts.json": json.dumps(MANIFEST)}
    for fact_id in (A, B):
        files |= {k.replace("facts/", f"{where}/"): v for k, v in fact_file(fact_id).items()}
    commit(root, files, "verify")
    return root


def drop(root: Path, where: str) -> str:
    return commit(
        root, {str(p.relative_to(root)): "" for p in (root / where).rglob("*.json")}, "drop"
    )


def test_each_verified_fact_of_a_deleted_collection(tmp_path: Path) -> None:
    root = collection_repo(tmp_path)
    gone = drop(root, "facts")
    found = deleted_collection_findings(root, {})
    assert [(f.code, f.severity, f.path) for f in found] == [
        ("V007", "error", str(root / "facts"))
    ] * 2
    assert {f.message.split()[2] for f in found} == {A, B}
    assert all(f.message.endswith(gone) for f in found)


def test_a_collection_at_the_top_is_found_too(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    files = {"tadu-facts.json": json.dumps(MANIFEST)}
    files |= {k.removeprefix("facts/"): v for k, v in fact_file(A).items()}
    commit(root, files, "verify")
    drop(root, ".")
    found = deleted_collection_findings(root, {})
    assert [f.message.split()[2] for f in found] == [A]


def test_a_moved_collection_is_not_a_deletion(tmp_path: Path) -> None:
    root = collection_repo(tmp_path)
    shutil.move(root / "facts", root / "moved")
    commit(root, {}, "move")
    live = {i: (f"moved/{i}", dict(sealed_fact(i, subject=i[-3:]))) for i in (A, B)}
    assert deleted_collection_findings(root, live) == ()


def test_a_manifest_standing_again_is_not_deleted(tmp_path: Path) -> None:
    root = collection_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": ""}, "drop manifest")
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST)}, "restore")
    assert deleted_collection_findings(root, {}) == ()


def test_shallow_history_gives_nothing(tmp_path: Path) -> None:
    root = collection_repo(tmp_path / "full")
    drop(root, "facts")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth", "1", f"file://{root}", str(clone))
    assert deleted_collection_findings(clone, {}) == ()


def test_a_git_failure_is_one_v016(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = collection_repo(tmp_path)
    drop(root, "facts")

    def broken(_top: Path, _directory: str) -> None:
        message = "stopped"
        raise HistoryError(message)

    monkeypatch.setattr("tadu.deleted_collection_findings.verified_history", broken)
    found = deleted_collection_findings(root, {})
    assert [(f.code, f.severity, f.path) for f in found] == [("V016", "warning", str(root))]
    assert "could not be read (stopped)" in found[0].message


def test_a_later_git_failure_keeps_what_was_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = collection_repo(tmp_path)
    drop(root, "facts")
    before = deleted_collection_findings(root, {})

    def broken(top: Path, directory: str) -> object:
        if directory == "facts":
            return verified_history(top, directory)
        message = "stopped"
        raise HistoryError(message)

    module = "tadu.deleted_collection_findings"
    names = ("facts/tadu-facts.json", "more/tadu-facts.json")
    monkeypatch.setattr(f"{module}.deleted_manifest_names", lambda _: names)
    monkeypatch.setattr(f"{module}.verified_history", broken)
    found = deleted_collection_findings(root, {})
    assert before
    assert found[:-1] == before
    assert found[-1].code == "V016"


def test_a_deleted_manifest_paired_with_a_similar_new_one_is_still_deleted(tmp_path: Path) -> None:
    root = collection_repo(tmp_path)
    files = dict.fromkeys((f"facts/closed/{A}.json", f"facts/closed/{B}.json"), "")
    commit(
        root,
        {"facts/tadu-facts.json": "", "other/tadu-facts.json": json.dumps(MANIFEST), **files},
        "move manifest",
    )
    found = deleted_collection_findings(root, {})
    assert {f.message.split()[2] for f in found} == {A, B}


def test_a_moved_and_edited_fact_is_named_on_its_live_file(tmp_path: Path) -> None:
    root = collection_repo(tmp_path)
    shutil.move(root / "facts", root / "moved")
    commit(root, {}, "move")
    live = {A: ("moved/a.json", dict(sealed_fact(A, subject=A[-3:], title="Edited")))}
    live[B] = ("moved/b.json", dict(sealed_fact(B, subject=B[-3:])))
    found = deleted_collection_findings(root, live)
    assert [(f.code, f.path) for f in found] == [("V007", "moved/a.json")]
