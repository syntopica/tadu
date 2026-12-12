import json
from datetime import date
from pathlib import Path

import pytest
from fact_history_repo import HistoryRepo
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, fact
from sealed_fact import sealed_fact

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
        "todo/inner/tadu-facts.json": json.dumps(MANIFEST),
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


def test_a_checkout_without_collections_has_none(tmp_path: Path) -> None:
    assert checkout_fact_findings(git_repo(tmp_path), TODAY) == ()


def test_history_findings_join_the_checkout_findings(shared_history_repo: HistoryRepo) -> None:
    found = checkout_fact_findings(shared_history_repo.root, TODAY)
    assert sum(f.code == "V007" for f in found) == 4
