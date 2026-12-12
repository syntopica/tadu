import json
from pathlib import Path

from sample_fact_tree import A, B, C, D, fact, tree

from tadu.build_fact_index import build_fact_index


def test_keys_by_id_and_lists_verified_successors(tmp_path: Path) -> None:
    col = tree(
        tmp_path,
        [
            fact(A),
            fact(B, supersedes=A),
            fact(C, supersedes=A),
            fact(D, state="claimed", supersedes=A),
        ],
    )
    index = build_fact_index((col,))
    assert sorted(index.facts) == [A, B, C, D]
    assert index.facts[A][0] is col
    assert index.successors == {A: (B, C)}


def test_skips_unreadable_and_bad_ids_first_path_wins(tmp_path: Path) -> None:
    col = tree(tmp_path, [fact(A, title="first")])
    (tmp_path / "open" / "0.json").write_text("{")
    (tmp_path / "open" / "1.json").write_text(json.dumps({"id": "nope"}))
    (tmp_path / "open" / "2.json").write_text(json.dumps({"title": "no id"}))
    (tmp_path / "open" / "zz.json").write_text(json.dumps(fact(A, title="second")))
    index = build_fact_index((col,))
    assert list(index.facts) == [A]
    assert index.facts[A][1]["title"] == "first"
