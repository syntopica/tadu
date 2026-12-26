import json
import shutil
from datetime import date
from pathlib import Path

import pytest
from fact_history_repo import HistoryRepo, fact_file
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, fact
from sealed_fact import sealed_fact
from write_files import write_files

from tadu.canonical_fact_text import canonical_fact_text
from tadu.checkout_fact_findings import checkout_fact_findings

TODAY = date(2026, 12, 12)


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("checkout"))
    stale = sealed_fact(A, review_after="2026-01-01", subject="s")
    broken = {**fact("f-bbbbbbbb-0000-4000-8000-000000000002", subject="b"), "title": "Changed"}
    files = {
        "facts/tadu-facts.json": json.dumps(MANIFEST),
        f"facts/closed/{A}.json": canonical_fact_text(stale),
        f"facts/closed/{broken['id']}.json": canonical_fact_text(broken),
        "bad/tadu-facts.json": json.dumps({"tadu": 2, "bogus": True}),
        ".tadu/inner/tadu-facts.json": json.dumps(MANIFEST),
    }
    commit(root, files, "facts")
    return root


def test_manifest_stale_evidence_and_file_findings_sorted(repo: Path) -> None:
    found = checkout_fact_findings(repo, TODAY)
    rows = [(Path(f.path).relative_to(repo).as_posix(), f.line, f.code) for f in found]
    assert rows == sorted(rows)
    codes = [(Path(f.path).parent.name, f.code) for f in found]
    assert ("bad", "K001") in codes
    assert ("inner", "K002") in codes
    assert ("closed", "V006") in codes
    assert ("closed", "V013") in codes
    assert ("closed", "V009") in codes


def test_the_checkout_is_listed_once(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    listed: list[Path] = []

    def listing(top: Path, _pathspec: str) -> tuple[str, ...]:
        listed.append(top)
        return ("facts/tadu-facts.json",)

    monkeypatch.setattr("tadu.find_fact_manifests.list_checkout_files", listing)
    checkout_fact_findings(repo, TODAY)
    assert listed == [repo]


def test_a_checkout_without_collections_has_none(tmp_path: Path) -> None:
    assert checkout_fact_findings(git_repo(tmp_path), TODAY) == ()


def test_history_findings_join_the_checkout_findings(shared_history_repo: HistoryRepo) -> None:
    found = checkout_fact_findings(shared_history_repo.root, TODAY)
    assert sum(f.code == "V007" for f in found) == 4


def test_a_deleted_collection_is_v007_through_doctor(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)}, "verify")
    gone = commit(root, {"facts/tadu-facts.json": "", f"facts/closed/{A}.json": ""}, "delete")
    found = [f for f in checkout_fact_findings(root, TODAY) if f.code == "V007"]
    assert [(Path(f.path).name, f.message.split()[2]) for f in found] == [("facts", A)]
    assert found[0].message.endswith(gone)


def test_a_moved_collection_is_not_v007_through_doctor(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)}, "verify")
    shutil.move(root / "facts", root / "moved")
    commit(root, {}, "move")
    assert "V007" not in {f.code for f in checkout_fact_findings(root, TODAY)}


def test_a_newer_version_file_is_v002_alone_unless_its_content_changed(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)}, "verify")
    newer = json.loads(canonical_fact_text(sealed_fact(A, subject=A[-3:])))
    newer["tadu"] = 3
    write_files(root, {f"facts/closed/{A}.json": json.dumps(newer)})
    codes = [f.code for f in checkout_fact_findings(root, TODAY)]
    assert codes == ["V002"]
    newer["title"] = "Edited"
    write_files(root, {f"facts/closed/{A}.json": json.dumps(newer)})
    codes = [f.code for f in checkout_fact_findings(root, TODAY)]
    assert codes == ["V002", "V007"]


def test_document_findings_join_the_checkout_findings(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    manifest = {**MANIFEST, "scan": ["docs/*.md"]}
    docs = {"docs/a.md": f"[[fact:{A}]]\n[[fact:f-dddddddd]]\n"}
    commit(root, {"facts/tadu-facts.json": json.dumps(manifest), **fact_file(A), **docs}, "docs")
    found = [f for f in checkout_fact_findings(root, TODAY) if f.code.startswith("D")]
    assert [(Path(f.path).name, f.line, f.code) for f in found] == [("a.md", 2, "D001")]
