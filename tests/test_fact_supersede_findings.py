from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import A, B, C
from sealed_fact import sealed_fact

from tadu.fact_supersede_findings import fact_supersede_findings


def messages(tmp_path: Path, facts: list[dict[str, object]], fact_id: str) -> list[str]:
    collection, files, index = fact_context(tmp_path, facts)
    data = next(f.data for f in files if f.data and f.data["id"] == fact_id)
    assert data is not None
    return [f.message for f in fact_supersede_findings(tmp_path, data, collection, index)]


def test_no_link_and_a_good_chain_have_none(tmp_path: Path) -> None:
    facts = [sealed_fact(A), sealed_fact(B, supersedes=A)]
    assert messages(tmp_path, facts, A) == []
    assert messages(tmp_path, facts, B) == []


def test_target_missing(tmp_path: Path) -> None:
    assert "does not exist" in messages(tmp_path, [sealed_fact(B, supersedes=A)], B)[0]


def test_fork_is_reported_on_each_successor(tmp_path: Path) -> None:
    facts = [sealed_fact(A), sealed_fact(B, supersedes=A), sealed_fact(C, supersedes=A)]
    assert "a fork" in messages(tmp_path, facts, B)[0]
    assert "a fork" in messages(tmp_path, facts, C)[0]


def test_cycle_is_reported_on_each_fact(tmp_path: Path) -> None:
    facts = [sealed_fact(A, supersedes=B), sealed_fact(B, supersedes=A)]
    assert "a cycle" in messages(tmp_path, facts, A)[0]
    assert "a cycle" in messages(tmp_path, facts, B)[0]


def test_a_claimed_fact_is_not_a_fork_or_cycle_member(tmp_path: Path) -> None:
    facts = [sealed_fact(A), claimed_fact(B, supersedes=A), sealed_fact(C, supersedes=A)]
    assert messages(tmp_path, facts, B) == []
    assert messages(tmp_path, facts, C) == []
