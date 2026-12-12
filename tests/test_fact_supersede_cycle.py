from pathlib import Path

from fact_context import fact_context
from sample_fact_tree import A, B, C, D
from sealed_fact import sealed_fact

from tadu.fact_supersede_cycle import fact_supersede_cycle


def test_self_and_two_node_cycles(tmp_path: Path) -> None:
    facts = [
        sealed_fact(A, supersedes=A),
        sealed_fact(B, supersedes=C),
        sealed_fact(C, supersedes=B),
    ]
    _, _, index = fact_context(tmp_path, facts)
    assert [fact_supersede_cycle(index, i) for i in (A, B, C)] == [True, True, True]


def test_chain_missing_and_tail_into_a_cycle(tmp_path: Path) -> None:
    facts = [
        sealed_fact(A),
        sealed_fact(B, supersedes=A),
        sealed_fact(C, supersedes=D),
        sealed_fact(D, supersedes=D),
    ]
    _, _, index = fact_context(tmp_path, facts)
    assert not fact_supersede_cycle(index, B)
    assert not fact_supersede_cycle(index, A)
    assert not fact_supersede_cycle(index, C)
    assert not fact_supersede_cycle(index, "f-00000000-0000-4000-8000-000000000000")
