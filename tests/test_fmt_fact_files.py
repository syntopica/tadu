import json
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B
from sealed_fact import sealed_fact

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_write_error import FactWriteError
from tadu.fmt_fact_files import fmt_fact_files


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shuffled = sealed_fact(A, subject="a")
    lossy = sealed_fact(B, subject="b", notes=[])
    files = {
        "facts/tadu-facts.json": json.dumps(MANIFEST),
        f"facts/closed/{A}.json": json.dumps(dict(reversed(list(shuffled.items())))),
        f"facts/closed/{B}.json": json.dumps(lossy),
        "facts/open/broken.json": "{",
    }
    commit(git_repo(tmp_path), files, "facts")
    return tmp_path


def test_dry_run_lists_the_rewritable_file_and_writes_nothing(repo: Path) -> None:
    path = repo / "facts" / "closed" / f"{A}.json"
    before = path.read_text()
    assert fmt_fact_files(repo, write=False) == (path,)
    assert path.read_text() == before


def test_write_rewrites_canonically_and_keeps_the_seal(repo: Path) -> None:
    path = repo / "facts" / "closed" / f"{A}.json"
    assert fmt_fact_files(repo, write=True) == (path,)
    assert path.read_text() == canonical_fact_text(sealed_fact(A, subject="a"))
    assert fmt_fact_files(repo, write=True) == ()


def test_a_file_changed_while_fmt_worked_is_refused(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = repo / "facts" / "closed" / f"{A}.json"
    monkeypatch.setattr("tadu.rewrite_fact_file.backlog_unchanged", lambda *_: False)
    with pytest.raises(FactWriteError):
        fmt_fact_files(repo, write=True)
    assert path.read_text().startswith('{"')
