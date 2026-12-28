import json
from datetime import date
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, fact
from sealed_fact import sealed_fact
from with_slashes import with_slashes

from tadu.canonical_fact_text import canonical_fact_text
from tadu.run_doctor import run_doctor


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("doctor"))
    stale = sealed_fact(A, review_after="2026-01-01")
    tampered = {**fact("f-bbbbbbbb-0000-4000-8000-000000000002", subject="b"), "title": "Changed"}
    files = {
        "facts/tadu-facts.json": json.dumps(MANIFEST),
        f"facts/closed/{A}.json": canonical_fact_text(stale),
        f"facts/closed/{tampered['id']}.json": canonical_fact_text(tampered),
    }
    commit(root, files, "facts")
    return root


def test_fact_findings_use_the_roots_paths_and_the_given_day(
    repo: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(repo)
    assert run_doctor((".",), as_json=True, today=date(2026, 12, 12)) == 1
    found = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    codes = {(f["code"], with_slashes(f["path"]).rsplit("/", 1)[-1][2:10]) for f in found}
    assert ("V006", "bbbbbbbb") in codes
    assert ("V013", "aaaaaaaa") in codes
    assert not any(f["code"] == "T001" for f in found)
    assert all(with_slashes(f["path"]).startswith("facts/") for f in found)


def test_today_defaults_to_the_local_day(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run_doctor((str(repo),), as_json=False) == 1
    assert "warning V013" in capsys.readouterr().out


def test_two_roots_of_one_checkout_report_once(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run_doctor((str(repo), str(repo / "facts")), as_json=False, today=date(2026, 12, 12))
    assert capsys.readouterr().out.count("V006") == 1
