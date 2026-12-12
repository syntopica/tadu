import json
import shutil
from datetime import date
from pathlib import Path

import pytest
from golden_fact_collection import FACT_ID
from golden_fact_only_repo import fact_only_repo

from tadu.prime_fact_lines import prime_fact_lines

TODAY = date(2026, 11, 15)


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fact_only_repo(tmp_path_factory.mktemp("lines") / "repo")


def test_one_line_per_collection_with_its_counts_and_command(repo: Path) -> None:
    expected = (
        "Facts facts (facts): 1 current, 0 retracted, 0 stale, 0 claimed. "
        "Read them with `tadu fact list --current --dir facts`; "
        "state a fact only from that list, with its citation."
    )
    assert prime_fact_lines((repo,), TODAY) == (expected,)


def test_a_stale_fact_is_counted_stale_not_current(repo: Path, tmp_path: Path) -> None:
    copy = Path(shutil.copytree(repo, tmp_path / "repo"))
    path = copy / "facts" / "closed" / f"{FACT_ID}.json"
    fact = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**fact, "review_after": "2026-01-01"}), encoding="utf-8")
    (line,) = prime_fact_lines((copy,), TODAY)
    assert "0 current, 0 retracted, 1 stale, 0 claimed" in line


def test_collections_are_sorted_by_directory(repo: Path, tmp_path: Path) -> None:
    copy = Path(shutil.copytree(repo, tmp_path / "repo"))
    shutil.copytree(copy / "facts", copy / "a" / "other")
    lines = prime_fact_lines((copy,), TODAY)
    assert [line.split(": ")[0] for line in lines] == [
        "Facts other (a/other)",
        "Facts facts (facts)",
    ]


def test_no_checkout_or_no_collection_gives_no_line(tmp_path: Path) -> None:
    assert prime_fact_lines((), TODAY) == ()
    assert prime_fact_lines((tmp_path,), TODAY) == ()
