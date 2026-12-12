from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.fact_usage_error import FactUsageError
from tadu.named_fact_id import named_fact_id


def test_full_id_prefix_and_refusals(tmp_path: Path) -> None:
    index = build_fact_index((tree(tmp_path, [fact(A), fact(B), fact(C)]),))
    assert named_fact_id(index, C) == C
    assert named_fact_id(index, "f-bbbbbbbb") == C
    with pytest.raises(FactUsageError, match=r"ambiguous fact id f-aaaaaaaa: f-aaaaaaaa-.*0001, "):
        named_fact_id(index, "f-aaaaaaaa")
    with pytest.raises(FactUsageError, match="too short"):
        named_fact_id(index, "f-aa")
    with pytest.raises(FactUsageError, match="no fact f-dddddddd"):
        named_fact_id(index, "f-dddddddd")
