"""Which records count as being about the same matter."""

import json
from datetime import date
from pathlib import Path

import pytest
from record_repo import add_check, add_finding, record_repo
from sample_fact_repo import CLAIMED
from sample_fact_tree import A, B, C, D

from tadu.related_records import related_records
from tadu.repository_record_index import repository_record_index

TODAY = date(2026, 12, 24)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def related(repo: Path, record_id: str) -> tuple[str, ...]:
    return related_records(repository_record_index(repo), record_id, TODAY)


def test_the_same_subject_comes_before_the_same_topic(repo: Path) -> None:
    check = add_check(repo, "d")
    assert related(repo, D) == (check, B, CLAIMED)


def test_what_it_rests_on_and_what_was_replaced_are_left_out(repo: Path) -> None:
    old = add_finding(repo, "a", "--fact", B)
    new = add_finding(repo, "a2", "--fact", D, "--corrects", old)
    assert related(repo, new) == (B, CLAIMED)
    assert A not in related(repo, old)
    assert related(repo, C) == ()


def test_another_collection_and_an_unknown_record_have_none(repo: Path) -> None:
    (repo / "other" / "open").mkdir()
    for name in ("tadu-facts.json", f"open/{CLAIMED}.json"):
        text = (repo / "facts" / name).read_text()
        (repo / "other" / name.replace("000000000005", "000000000006")).write_text(
            text.replace("000000000005", "000000000006")
        )
    other = CLAIMED.replace("000000000005", "000000000006")
    assert json.loads((repo / "other" / "open" / f"{other}.json").read_text())["id"] == other
    assert related(repo, other) == ()
    assert other not in related(repo, D)
    assert related(repo, "f-eeeeeeee-0000-4000-8000-000000000009") == ()
