from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.resolve_fact_id import resolve_fact_id


def test_resolve(tmp_path: Path) -> None:
    index = build_fact_index((tree(tmp_path, [fact(A), fact(B), fact(C)]),))
    assert resolve_fact_id(index, A) == A
    assert resolve_fact_id(index, "f-bbbbbbbb") == C
    assert resolve_fact_id(index, "f-aaaaaaaa") == (A, B)


@pytest.mark.parametrize(
    "text", ["f-aaaaaaa", "f-ffffffff", "aaaaaaaa", "f-AAAAAAAA", "", "f-aaaaaaaa\n"]
)
def test_none(tmp_path: Path, text: str) -> None:
    index = build_fact_index((tree(tmp_path, [fact(A)]),))
    assert resolve_fact_id(index, text) == ()
