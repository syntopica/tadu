from pathlib import Path

from sample_fact_tree import A, B, fact, tree

from tadu.allowed_citations import allowed_citations
from tadu.build_fact_index import build_fact_index


def test_only_allow_markers_count(tmp_path: Path) -> None:
    index = build_fact_index((tree(tmp_path, [fact(A), fact(B, subject="b")]),))
    citations = ((1, A, True), (2, B, False), (3, "f-zzzz", True), (4, "f-aaaaaaaa", True))
    assert allowed_citations(index, citations) == {
        (1, A),
        (3, ()),
        (4, (A, B)),
    }
