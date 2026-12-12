from datetime import date
from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, D, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.fact_status import fact_status

TODAY = date(2026, 12, 12)


def status(
    tmp_path: Path, facts: list[dict[str, object]], fact_id: str, today: date = TODAY
) -> str:
    tmp_path.mkdir(exist_ok=True)
    return fact_status(build_fact_index((tree(tmp_path, facts),)), fact_id, today)


def test_chain(tmp_path: Path) -> None:
    facts = [fact(A), fact(B, supersedes=A), fact(C, supersedes=B)]
    assert [status(tmp_path, facts, i) for i in (A, B, C)] == [
        "superseded",
        "superseded",
        "current",
    ]


def test_claimed_successor_leaves_current(tmp_path: Path) -> None:
    facts = [fact(A), fact(B, state="claimed", supersedes=A)]
    assert status(tmp_path, facts, A) == "current"
    assert status(tmp_path, facts, B) == "claimed"


def test_retraction_and_its_successor(tmp_path: Path) -> None:
    facts = [fact(A), fact(B, supersedes=A, value=None), fact(D, supersedes=B)]
    assert status(tmp_path, facts, B) == "superseded"
    assert status(tmp_path / "x", facts[:2], B) == "retracted"
    assert status(tmp_path, facts, D) == "current"


@pytest.mark.parametrize("state", ["refuted", "dropped"])
def test_closed_states(tmp_path: Path, state: str) -> None:
    assert status(tmp_path, [fact(A, state=state)], A) == state


def test_stale_flips_the_day_after(tmp_path: Path) -> None:
    facts = [fact(A, predicate="rent", as_of="2026-12-01")]
    assert status(tmp_path, facts, A, date(2026, 12, 31)) == "current"
    assert status(tmp_path, facts, A, date(2027, 1, 1)) == "stale"


def test_retraction_never_stale(tmp_path: Path) -> None:
    facts = [fact(A, predicate="rent", as_of="2020-01-01", value=None)]
    assert status(tmp_path, facts, A) == "retracted"


def test_review_after_wins(tmp_path: Path) -> None:
    facts = [fact(A, review_after="2026-12-11")]
    assert status(tmp_path, facts, A) == "stale"
    assert status(tmp_path, [fact(A, review_after="2026-12-12")], A) == "current"


@pytest.mark.parametrize(
    "change",
    [{"predicate": "status"}, {"predicate": "unknown"}, {"predicate": "rent", "as_of": "bad"}],
)
def test_no_staleness(tmp_path: Path, change: dict[str, object]) -> None:
    assert status(tmp_path, [fact(A, **{"as_of": "2000-01-01", **change})], A) == "current"
