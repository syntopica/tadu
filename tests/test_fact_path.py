from pathlib import Path

from sample_fact_tree import A, fact, tree

from tadu.fact_path import fact_path


def test_state_picks_the_folder(tmp_path: Path) -> None:
    collection = tree(tmp_path, [])
    assert fact_path(collection, fact(A, state="claimed")) == tmp_path / "open" / f"{A}.json"
    assert fact_path(collection, fact(A)) == tmp_path / "closed" / f"{A}.json"
